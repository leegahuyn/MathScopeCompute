import { contextBridge, ipcRenderer } from 'electron'
import type { LspEvent, MathScopeApi, VerifyClaimInput, VerifyEvent } from '../shared/contracts'

const api: MathScopeApi = {
  doctor: () => ipcRenderer.invoke('mathscope:doctor'),
  workspace: {
    choose: () => ipcRenderer.invoke('mathscope:workspace:choose'),
    trust: (value) => ipcRenderer.invoke('mathscope:workspace:trust', value),
    readText: (relativePath) => ipcRenderer.invoke('mathscope:workspace:readText', relativePath),
    writeText: (relativePath, text) =>
      ipcRenderer.invoke('mathscope:workspace:writeText', { relativePath, text }),
    prepare: () => ipcRenderer.invoke('mathscope:workspace:prepare'),
  },
  lsp: {
    start: () => ipcRenderer.invoke('mathscope:lsp:start'),
    stop: () => ipcRenderer.invoke('mathscope:lsp:stop'),
    open: (relativePath, text) =>
      ipcRenderer.invoke('mathscope:lsp:open', { relativePath, text }),
    change: (relativePath, text) =>
      ipcRenderer.invoke('mathscope:lsp:change', { relativePath, text }),
    onEvent: (callback: (event: LspEvent) => void) => {
      const handler = (_event: Electron.IpcRendererEvent, payload: LspEvent) => callback(payload)
      ipcRenderer.on('mathscope:lsp:event', handler)
      return () => ipcRenderer.removeListener('mathscope:lsp:event', handler)
    },
  },
  verify: {
    start: (input: VerifyClaimInput) => ipcRenderer.invoke('mathscope:verify:start', input),
    cancel: (jobId) => ipcRenderer.invoke('mathscope:job:cancel', jobId),
    onEvent: (callback: (event: VerifyEvent) => void) => {
      const handler = (_event: Electron.IpcRendererEvent, payload: VerifyEvent) => callback(payload)
      ipcRenderer.on('mathscope:verify:event', handler)
      return () => ipcRenderer.removeListener('mathscope:verify:event', handler)
    },
  },
  ledger: {
    list: () => ipcRenderer.invoke('mathscope:ledger:list'),
    invalidate: (claimId, objectRevision, claimRevision, reason) =>
      ipcRenderer.invoke('mathscope:ledger:invalidate', {
        claimId,
        objectRevision,
        claimRevision,
        reason,
      }),
  },
}

contextBridge.exposeInMainWorld('mathscope', api)
