import { app, BrowserWindow, dialog, ipcMain, session } from 'electron'
import path from 'node:path'
import { randomUUID } from 'node:crypto'
import { fileURLToPath, pathToFileURL } from 'node:url'
import type { VerifyClaimInput } from '../shared/contracts'
import {
  LeanLsp,
  appendLedger,
  cancelJob,
  invalidateClaim,
  listLedger,
  prepareWorkspace,
  readWorkspaceText,
  runDoctor,
  verifyClaim,
  writeWorkspaceText,
} from './lean'

app.enableSandbox()

const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)
const productionIndexPath = path.join(__dirname, '..', 'dist', 'index.html')
const productionIndexUrl = pathToFileURL(productionIndexPath).href

function isTrustedRendererUrl(url: string): boolean {
  const dev = process.env.VITE_DEV_SERVER_URL
  if (dev) {
    try {
      return new URL(url).origin === new URL(dev).origin
    } catch {
      return false
    }
  }
  return url === productionIndexUrl
}

let mainWindow: BrowserWindow | null = null
let workspaceRoot: string | null = null
let workspaceTrusted = false
let lsp: LeanLsp | null = null

function assertTrustedSender(event: Electron.IpcMainInvokeEvent) {
  if (!mainWindow || event.sender.id !== mainWindow.webContents.id) {
    throw new Error('Rejected IPC from an untrusted renderer.')
  }
  const url = event.senderFrame?.url ?? ''
  if (!isTrustedRendererUrl(url)) {
    throw new Error('Rejected IPC from an unexpected origin.')
  }
}

function requireWorkspace(): string {
  if (!workspaceRoot) throw new Error('Choose a Lean workspace first.')
  return workspaceRoot
}

function requireTrustedWorkspace(): string {
  const root = requireWorkspace()
  if (!workspaceTrusted) {
    throw new Error('Trust the selected Lean workspace before running Lean or writing project files.')
  }
  return root
}

function registerIpc() {
  ipcMain.handle('mathscope:doctor', async (event) => {
    assertTrustedSender(event)
    return await runDoctor(workspaceRoot)
  })

  ipcMain.handle('mathscope:workspace:choose', async (event) => {
    assertTrustedSender(event)
    const result = await dialog.showOpenDialog(mainWindow!, {
      title: 'Choose a Lean/Lake workspace',
      properties: ['openDirectory'],
    })
    if (result.canceled || result.filePaths.length === 0) return null
    workspaceRoot = result.filePaths[0]
    workspaceTrusted = false
    await lsp?.stop()
    lsp = null
    return workspaceRoot
  })

  ipcMain.handle('mathscope:workspace:trust', async (event, value: boolean) => {
    assertTrustedSender(event)
    requireWorkspace()
    workspaceTrusted = value === true
  })

  ipcMain.handle('mathscope:workspace:readText', async (event, relativePath: string) => {
    assertTrustedSender(event)
    return await readWorkspaceText(requireWorkspace(), relativePath)
  })

  ipcMain.handle(
    'mathscope:workspace:writeText',
    async (event, payload: { relativePath: string; text: string }) => {
      assertTrustedSender(event)
      await writeWorkspaceText(requireTrustedWorkspace(), payload.relativePath, payload.text)
    },
  )

  ipcMain.handle('mathscope:workspace:prepare', async (event) => {
    assertTrustedSender(event)
    return await prepareWorkspace(requireTrustedWorkspace())
  })

  ipcMain.handle('mathscope:lsp:start', async (event) => {
    assertTrustedSender(event)
    const root = requireTrustedWorkspace()
    await lsp?.stop()
    lsp = new LeanLsp(root, (payload) => {
      mainWindow?.webContents.send('mathscope:lsp:event', payload)
    })
    await lsp.start()
    return { sessionId: lsp.sessionId }
  })

  ipcMain.handle('mathscope:lsp:stop', async (event) => {
    assertTrustedSender(event)
    await lsp?.stop()
    lsp = null
  })

  ipcMain.handle(
    'mathscope:lsp:open',
    async (event, payload: { relativePath: string; text: string }) => {
      assertTrustedSender(event)
      if (!lsp) throw new Error('Start the Lean language server first.')
      lsp.open(payload.relativePath, payload.text)
    },
  )

  ipcMain.handle(
    'mathscope:lsp:change',
    async (event, payload: { relativePath: string; text: string }) => {
      assertTrustedSender(event)
      if (!lsp) throw new Error('Start the Lean language server first.')
      lsp.change(payload.relativePath, payload.text)
    },
  )

  ipcMain.handle('mathscope:verify:start', async (event, input: VerifyClaimInput) => {
    assertTrustedSender(event)
    const root = requireTrustedWorkspace()
    const jobId = randomUUID()
    setTimeout(() => {
      void verifyClaim(root, input, jobId)
        .then(async (result) => {
          await appendLedger(root, result.evidence)
          mainWindow?.webContents.send('mathscope:verify:event', {
            jobId,
            type: 'completed',
            result,
          })
        })
        .catch((error) => {
          mainWindow?.webContents.send('mathscope:verify:event', {
            jobId,
            type: 'failed',
            error: String(error),
          })
        })
    }, 0)
    return { jobId }
  })

  ipcMain.handle('mathscope:job:cancel', async (event, jobId: string) => {
    assertTrustedSender(event)
    cancelJob(jobId)
  })

  ipcMain.handle('mathscope:ledger:list', async (event) => {
    assertTrustedSender(event)
    return await listLedger(requireWorkspace())
  })

  ipcMain.handle(
    'mathscope:ledger:invalidate',
    async (
      event,
      payload: {
        claimId: string
        objectRevision: number
        claimRevision: number
        reason: string
      },
    ) => {
      assertTrustedSender(event)
      return await invalidateClaim(
        requireTrustedWorkspace(),
        payload.claimId,
        payload.objectRevision,
        payload.claimRevision,
        payload.reason,
      )
    },
  )
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1480,
    height: 960,
    minWidth: 1024,
    minHeight: 700,
    show: false,
    backgroundColor: '#07141f',
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
      webSecurity: true,
    },
  })

  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  mainWindow.webContents.on('will-navigate', (event, url) => {
    if (!isTrustedRendererUrl(url)) event.preventDefault()
  })

  session.defaultSession.setPermissionRequestHandler((_webContents, _permission, callback) => {
    callback(false)
  })
  session.defaultSession.setPermissionCheckHandler(() => false)

  const devServer = process.env.VITE_DEV_SERVER_URL
  if (devServer) {
    void mainWindow.loadURL(devServer)
  } else {
    void mainWindow.loadFile(productionIndexPath)
  }

  mainWindow.once('ready-to-show', () => mainWindow?.show())
  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

registerIpc()

app.whenReady().then(() => {
  createWindow()
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow()
  })
})

app.on('window-all-closed', async () => {
  await lsp?.stop()
  if (process.platform !== 'darwin') app.quit()
})
