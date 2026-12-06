import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process'
import { createHash, randomUUID } from 'node:crypto'
import {
  access,
  appendFile,
  mkdir,
  readFile,
  rm,
  writeFile,
} from 'node:fs/promises'
import { constants as fsConstants } from 'node:fs'
import { homedir } from 'node:os'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import type {
  DoctorCheck,
  DoctorReport,
  InvalidationRecord,
  LedgerEntry,
  LspEvent,
  VerificationEvidence,
  VerifyClaimInput,
  VerifyResult,
} from '../shared/contracts'

const MAX_CAPTURE = 2_000_000
const DEFAULT_TIMEOUT = 120_000
const BUILD_TIMEOUT = 20 * 60_000

function leanEnv(): NodeJS.ProcessEnv {
  const env = { ...process.env }
  const elanBin = path.join(homedir(), '.elan', 'bin')
  const current = env.PATH ?? env.Path ?? ''
  if (!current.split(path.delimiter).includes(elanBin)) {
    env.PATH = [elanBin, current].filter(Boolean).join(path.delimiter)
  }
  return env
}

async function exists(filePath: string): Promise<boolean> {
  try {
    await access(filePath, fsConstants.F_OK)
    return true
  } catch {
    return false
  }
}

export function safeResolve(root: string, relativePath: string): string {
  if (!relativePath || path.isAbsolute(relativePath)) {
    throw new Error('Only non-empty relative workspace paths are allowed.')
  }
  const resolved = path.resolve(root, relativePath)
  const rel = path.relative(root, resolved)
  if (rel.startsWith('..') || path.isAbsolute(rel)) {
    throw new Error('Path escapes the selected workspace.')
  }
  return resolved
}

function terminateProcessTree(
  child: ChildProcessWithoutNullStreams,
  force = false,
) {
  if (!child.pid) return

  if (process.platform === 'win32') {
    const args = ['/PID', String(child.pid), '/T']
    if (force) args.push('/F')
    const killer = spawn('taskkill', args, {
      shell: false,
      windowsHide: true,
      stdio: 'ignore',
    })
    killer.on('error', () => {
      child.kill(force ? 'SIGKILL' : 'SIGTERM')
    })
    return
  }

  try {
    process.kill(-child.pid, force ? 'SIGKILL' : 'SIGTERM')
  } catch {
    child.kill(force ? 'SIGKILL' : 'SIGTERM')
  }
}

async function captureCommand(
  command: string,
  args: string[],
  cwd: string | undefined,
  timeoutMs = DEFAULT_TIMEOUT,
  onSpawn?: (child: ChildProcessWithoutNullStreams) => void,
): Promise<{ exitCode: number | null; stdout: string; stderr: string; timedOut: boolean }> {
  return await new Promise((resolve) => {
    let stdout = ''
    let stderr = ''
    let settled = false
    let timer: NodeJS.Timeout | undefined
    const child = spawn(command, args, {
      cwd,
      env: leanEnv(),
      shell: false,
      windowsHide: true,
      detached: process.platform !== 'win32',
      stdio: 'pipe',
    })
    onSpawn?.(child)

    const finish = (result: {
      exitCode: number | null
      stdout: string
      stderr: string
      timedOut: boolean
    }) => {
      if (settled) return
      settled = true
      if (timer) clearTimeout(timer)
      resolve(result)
    }

    child.stdout.on('data', (chunk) => {
      if (stdout.length < MAX_CAPTURE) stdout += chunk.toString('utf8')
    })
    child.stderr.on('data', (chunk) => {
      if (stderr.length < MAX_CAPTURE) stderr += chunk.toString('utf8')
    })
    child.on('error', (error) => {
      stderr += String(error)
      finish({ exitCode: null, stdout, stderr, timedOut: false })
    })
    child.on('close', (code) =>
      finish({ exitCode: code, stdout, stderr, timedOut: false }),
    )

    timer = setTimeout(() => {
      terminateProcessTree(child, false)
      setTimeout(() => {
        if (child.exitCode === null) terminateProcessTree(child, true)
      }, 1500).unref()
      finish({ exitCode: null, stdout, stderr, timedOut: true })
    }, timeoutMs)
  })
}

async function versionCheck(
  id: string,
  label: string,
  command: string,
  args: string[],
): Promise<DoctorCheck> {
  const result = await captureCommand(command, args, undefined, 8_000)
  const detail = (result.stdout || result.stderr).trim().split('\n')[0] || 'not found'
  return {
    id,
    label,
    status: result.exitCode === 0 ? 'pass' : 'fail',
    detail,
  }
}

export async function runDoctor(workspaceRoot: string | null): Promise<DoctorReport> {
  const checks: DoctorCheck[] = [
    { id: 'node', label: 'Node runtime', status: 'pass', detail: process.version },
  ]

  checks.push(await versionCheck('elan', 'Elan', 'elan', ['--version']))
  checks.push(await versionCheck('lean', 'Lean', 'lean', ['--version']))
  checks.push(await versionCheck('lake', 'Lake', 'lake', ['--version']))
  checks.push(await versionCheck('git', 'Git', 'git', ['--version']))

  if (!workspaceRoot) {
    checks.push({
      id: 'workspace',
      label: 'Lean workspace',
      status: 'warn',
      detail: 'Select a workspace to inspect project files.',
    })
    return { workspaceRoot, generatedAt: new Date().toISOString(), checks }
  }

  checks.push({
    id: 'workspace',
    label: 'Lean workspace',
    status: 'pass',
    detail: workspaceRoot,
  })

  const toolchainPath = path.join(workspaceRoot, 'lean-toolchain')
  const lakeToml = path.join(workspaceRoot, 'lakefile.toml')
  const lakeLean = path.join(workspaceRoot, 'lakefile.lean')
  const manifest = path.join(workspaceRoot, 'lake-manifest.json')
  const c014 = path.join(workspaceRoot, 'MathScope', 'Claims', 'C014.lean')

  const hasToolchain = await exists(toolchainPath)
  const hasToml = await exists(lakeToml)
  const hasLeanLakefile = await exists(lakeLean)
  const hasManifest = await exists(manifest)
  const hasC014 = await exists(c014)

  const expectedToolchain = hasToolchain
    ? (await readFile(toolchainPath, 'utf8')).trim()
    : null

  checks.push({
    id: 'lean-toolchain',
    label: 'lean-toolchain',
    status: hasToolchain ? 'pass' : 'fail',
    detail: expectedToolchain ?? 'missing',
  })

  if (expectedToolchain) {
    const installed = await captureCommand('elan', ['toolchain', 'list'], undefined, 8_000)
    const isInstalled =
      installed.exitCode === 0 &&
      installed.stdout
        .split(/\r?\n/)
        .some((line) => line.trim().split(/\s+/)[0] === expectedToolchain)
    checks.push({
      id: 'project-toolchain-installed',
      label: 'Pinned Lean toolchain installed',
      status: isInstalled ? 'pass' : 'warn',
      detail: isInstalled
        ? expectedToolchain
        : `${expectedToolchain} is not installed yet. The explicit Prepare action may let Elan install it.`,
    })
  }
  checks.push({
    id: 'lakefile',
    label: 'Lake project',
    status: hasToml || hasLeanLakefile ? 'pass' : 'fail',
    detail: hasToml ? 'lakefile.toml' : hasLeanLakefile ? 'lakefile.lean' : 'missing',
  })
  checks.push({
    id: 'manifest',
    label: 'Dependency lock',
    status: hasManifest ? 'pass' : 'warn',
    detail: hasManifest
      ? 'lake-manifest.json present'
      : 'missing — use “Prepare workspace” to run lake update + cache download before formal evidence',
  })
  checks.push({
    id: 'c014',
    label: 'C-014 module',
    status: hasC014 ? 'pass' : 'warn',
    detail: hasC014 ? 'MathScope/Claims/C014.lean' : 'not found',
  })

  return { workspaceRoot, generatedAt: new Date().toISOString(), checks }
}

class JsonRpcFramer {
  private buffer = Buffer.alloc(0)
  constructor(private readonly onMessage: (message: any) => void) {}

  push(chunk: Buffer) {
    this.buffer = Buffer.concat([this.buffer, chunk])
    while (true) {
      const headerEnd = this.buffer.indexOf('\r\n\r\n')
      if (headerEnd < 0) return
      const headerText = this.buffer.subarray(0, headerEnd).toString('ascii')
      const match = /Content-Length:\s*(\d+)/i.exec(headerText)
      if (!match) {
        this.buffer = this.buffer.subarray(headerEnd + 4)
        continue
      }
      const length = Number(match[1])
      const bodyStart = headerEnd + 4
      if (this.buffer.length < bodyStart + length) return
      const body = this.buffer.subarray(bodyStart, bodyStart + length).toString('utf8')
      this.buffer = this.buffer.subarray(bodyStart + length)
      try {
        this.onMessage(JSON.parse(body))
      } catch {
        // Keep the editor alive even if a malformed frame is observed.
      }
    }
  }
}

export class LeanLsp {
  readonly sessionId = randomUUID()
  private child: ChildProcessWithoutNullStreams | null = null
  private requestId = 1
  private pending = new Map<
    number,
    { resolve: (value: any) => void; reject: (reason?: any) => void }
  >()
  private versions = new Map<string, number>()
  private initialized = false

  constructor(
    private readonly root: string,
    private readonly emit: (event: LspEvent) => void,
  ) {}

  private send(payload: any) {
    if (!this.child) throw new Error('Lean language server is not running.')
    const body = JSON.stringify(payload)
    const framed = `Content-Length: ${Buffer.byteLength(body, 'utf8')}\r\n\r\n${body}`
    this.child.stdin.write(framed)
  }

  private request(method: string, params: any, timeoutMs = 15_000): Promise<any> {
    const id = this.requestId++
    this.send({ jsonrpc: '2.0', id, method, params })
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id)
        reject(new Error(`LSP request timeout: ${method}`))
      }, timeoutMs)
      this.pending.set(id, {
        resolve: (value) => {
          clearTimeout(timer)
          resolve(value)
        },
        reject: (reason) => {
          clearTimeout(timer)
          reject(reason)
        },
      })
    })
  }

  private onMessage = (message: any) => {
    if (typeof message?.id === 'number' && ('result' in message || 'error' in message)) {
      const pending = this.pending.get(message.id)
      if (!pending) return
      this.pending.delete(message.id)
      if (message.error) pending.reject(new Error(message.error.message ?? 'LSP error'))
      else pending.resolve(message.result)
      return
    }

    if (message?.method === 'textDocument/publishDiagnostics') {
      this.emit({
        sessionId: this.sessionId,
        type: 'diagnostics',
        uri: message.params?.uri,
        diagnostics: message.params?.diagnostics ?? [],
      })
    }
  }

  async start() {
    if (this.child) return
    this.emit({ sessionId: this.sessionId, type: 'status', status: 'starting' })
    this.child = spawn('lake', ['serve'], {
      cwd: this.root,
      env: leanEnv(),
      shell: false,
      windowsHide: true,
      detached: process.platform !== 'win32',
      stdio: 'pipe',
    })
    const framer = new JsonRpcFramer(this.onMessage)
    this.child.stdout.on('data', (chunk: Buffer) => framer.push(chunk))
    this.child.stderr.on('data', (chunk: Buffer) =>
      this.emit({
        sessionId: this.sessionId,
        type: 'stderr',
        text: chunk.toString('utf8'),
      }),
    )
    this.child.on('close', (code) => {
      this.child = null
      this.initialized = false
      this.emit({
        sessionId: this.sessionId,
        type: 'status',
        status: `stopped (${code ?? 'no code'})`,
      })
    })
    this.child.on('error', (error) =>
      this.emit({
        sessionId: this.sessionId,
        type: 'status',
        status: `error: ${String(error)}`,
      }),
    )

    const rootUri = pathToFileURL(this.root).href
    await this.request('initialize', {
      processId: process.pid,
      clientInfo: { name: 'MathScope', version: '0.2.1.1' },
      rootUri,
      workspaceFolders: [{ uri: rootUri, name: path.basename(this.root) }],
      capabilities: {
        workspace: { configuration: false },
        textDocument: {
          synchronization: { dynamicRegistration: false, didSave: true },
          publishDiagnostics: { relatedInformation: true },
        },
      },
      initializationOptions: { hasWidgets: false },
    })
    this.send({ jsonrpc: '2.0', method: 'initialized', params: {} })
    this.initialized = true
    this.emit({ sessionId: this.sessionId, type: 'status', status: 'ready' })
  }

  open(relativePath: string, text: string) {
    if (!this.initialized) throw new Error('LSP not initialized.')
    const fullPath = safeResolve(this.root, relativePath)
    const uri = pathToFileURL(fullPath).href
    this.versions.set(uri, 1)
    this.send({
      jsonrpc: '2.0',
      method: 'textDocument/didOpen',
      params: {
        textDocument: { uri, languageId: 'lean4', version: 1, text },
      },
    })
  }

  change(relativePath: string, text: string) {
    if (!this.initialized) throw new Error('LSP not initialized.')
    const uri = pathToFileURL(safeResolve(this.root, relativePath)).href
    const version = (this.versions.get(uri) ?? 0) + 1
    this.versions.set(uri, version)
    this.send({
      jsonrpc: '2.0',
      method: 'textDocument/didChange',
      params: {
        textDocument: { uri, version },
        contentChanges: [{ text }],
      },
    })
  }

  async stop() {
    const child = this.child
    if (!child) return
    try {
      await this.request('shutdown', null, 3_000)
      this.send({ jsonrpc: '2.0', method: 'exit', params: null })
    } catch {
      terminateProcessTree(child, false)
    }
    setTimeout(() => {
      if (child.exitCode === null) terminateProcessTree(child, true)
    }, 1_500).unref()
    this.child = null
    this.initialized = false
  }
}

function sha256(data: string | Buffer): string {
  return createHash('sha256').update(data).digest('hex')
}

async function hashFile(filePath: string): Promise<string> {
  return sha256(await readFile(filePath))
}

async function dependencyHash(root: string): Promise<string> {
  const candidates = ['lean-toolchain', 'lakefile.toml', 'lakefile.lean', 'lake-manifest.json']
  const parts: string[] = []
  for (const name of candidates) {
    const filePath = path.join(root, name)
    if (await exists(filePath)) parts.push(name, await readFile(filePath, 'utf8'))
  }
  return sha256(parts.join('\n---\n'))
}

async function environmentHash(root: string): Promise<string> {
  const lean = await captureCommand('lean', ['--version'], root, 8_000)
  const lake = await captureCommand('lake', ['--version'], root, 8_000)
  const toolchainPath = path.join(root, 'lean-toolchain')
  const toolchain = (await exists(toolchainPath))
    ? await readFile(toolchainPath, 'utf8')
    : 'missing'
  return sha256([lean.stdout, lean.stderr, lake.stdout, lake.stderr, toolchain].join('\n'))
}

interface JobState {
  cancelled: boolean
  child: ChildProcessWithoutNullStreams | null
}
const jobs = new Map<string, JobState>()

export function cancelJob(jobId: string) {
  const job = jobs.get(jobId)
  if (!job) return
  job.cancelled = true
  if (job.child) {
    terminateProcessTree(job.child, false)
    setTimeout(() => {
      if (job.child && job.child.exitCode === null) terminateProcessTree(job.child, true)
    }, 1_000).unref()
  }
}

export async function prepareWorkspace(root: string) {
  const update = await captureCommand('lake', ['update'], root, BUILD_TIMEOUT)
  if (update.exitCode !== 0 || update.timedOut) return update

  const cache = await captureCommand('lake', ['exe', 'cache', 'get'], root, BUILD_TIMEOUT)
  return {
    exitCode: cache.exitCode,
    timedOut: cache.timedOut,
    stdout: [update.stdout, cache.stdout].filter(Boolean).join('\n'),
    stderr: [update.stderr, cache.stderr].filter(Boolean).join('\n'),
  }
}

export async function verifyClaim(
  root: string,
  input: VerifyClaimInput,
  jobId: string = randomUUID(),
): Promise<VerifyResult> {
  const job: JobState = { cancelled: false, child: null }
  jobs.set(jobId, job)
  const createdAt = new Date().toISOString()
  const fullFile = safeResolve(root, input.relativeFile)
  const manifestPath = path.join(root, 'lake-manifest.json')
  const sourceHashBefore = (await exists(fullFile)) ? await hashFile(fullFile) : sha256('')
  const dependencyLockHash = await dependencyHash(root)
  const envHash = await environmentHash(root)

  const evidence: VerificationEvidence = {
    id: randomUUID(),
    createdAt,
    kind: 'FORMAL_VERIFICATION',
    claimId: input.claimId,
    claimRevision: input.claimRevision,
    objectRevision: input.objectRevision,
    statement: `${input.moduleName}.${input.declarationName}`,
    state: {
      truth: 'OPEN',
      evidence: 'NONE',
      run: 'ERROR',
      freshness: 'CURRENT',
      trust: 'UNCONDITIONAL',
    },
    sourceHash: sourceHashBefore,
    environmentHash: envHash,
    dependencyLockHash,
    command: [],
    exitCode: null,
    stdout: '',
    stderr: '',
    axiomAuditOutput: '',
    discardedAsStaleResult: false,
  }

  try {
    if (!(await exists(fullFile))) {
      evidence.stderr = `Source file not found: ${input.relativeFile}`
      return { jobId, evidence }
    }
    if (!(await exists(manifestPath))) {
      evidence.stderr =
        'Dependency lock missing: lake-manifest.json. Run Prepare workspace first.'
      return { jobId, evidence }
    }

    evidence.command = ['lake', 'build']
    const build = await captureCommand(
      'lake',
      ['build'],
      root,
      BUILD_TIMEOUT,
      (child) => (job.child = child),
    )
    evidence.stdout += build.stdout
    evidence.stderr += build.stderr
    evidence.exitCode = build.exitCode

    if (job.cancelled) {
      evidence.state.run = 'CANCELLED'
      return { jobId, evidence }
    }
    if (build.timedOut) {
      evidence.state.run = 'TIMEOUT'
      return { jobId, evidence }
    }
    if (build.exitCode !== 0) {
      evidence.state.run = 'ERROR'
      return { jobId, evidence }
    }

    const directArgs = ['env', 'lean', input.relativeFile]
    evidence.command = ['lake', ...directArgs]
    const direct = await captureCommand(
      'lake',
      directArgs,
      root,
      BUILD_TIMEOUT,
      (child) => (job.child = child),
    )
    evidence.stdout += '\n' + direct.stdout
    evidence.stderr += '\n' + direct.stderr
    evidence.exitCode = direct.exitCode

    if (job.cancelled) {
      evidence.state.run = 'CANCELLED'
      return { jobId, evidence }
    }
    if (direct.timedOut) {
      evidence.state.run = 'TIMEOUT'
      return { jobId, evidence }
    }
    if (direct.exitCode !== 0) {
      evidence.state.run = 'ERROR'
      return { jobId, evidence }
    }

    const auditDir = path.join(root, '.mathscope', 'audits')
    await mkdir(auditDir, { recursive: true })
    const auditRelative = path.join('.mathscope', 'audits', `${jobId}.lean`)
    const auditFull = safeResolve(root, auditRelative)
    const qualified = `${input.moduleName}.${input.declarationName}`
    await writeFile(
      auditFull,
      `import ${input.moduleName}\n#print axioms ${qualified}\n`,
      'utf8',
    )
    const audit = await captureCommand(
      'lake',
      ['env', 'lean', auditRelative],
      root,
      DEFAULT_TIMEOUT,
      (child) => (job.child = child),
    )
    evidence.axiomAuditOutput = (audit.stdout + '\n' + audit.stderr).trim()
    await rm(auditFull, { force: true })

    if (audit.timedOut) {
      evidence.state.run = 'TIMEOUT'
      evidence.stderr += '\nAxiom audit timed out; FORMAL evidence was not issued.'
      return { jobId, evidence }
    }
    if (audit.exitCode !== 0) {
      evidence.state.run = 'ERROR'
      evidence.stderr += '\nAxiom audit failed; FORMAL evidence was not issued.'
      return { jobId, evidence }
    }

    const sourceHashAfter = await hashFile(fullFile)
    if (sourceHashAfter !== sourceHashBefore) {
      evidence.discardedAsStaleResult = true
      evidence.state.run = 'SUCCESS'
      evidence.state.freshness = 'STALE'
      evidence.state.evidence = 'NONE'
      evidence.state.truth = 'OPEN'
      evidence.stderr +=
        '\nSource changed during verification. Result kept as history but not issued as evidence.'
      return { jobId, evidence }
    }

    evidence.state.run = 'SUCCESS'
    evidence.state.evidence = 'FORMAL'

    const ledger = await listLedger(root)
    const invalidatedAfterStart = ledger.some(
      (entry) =>
        entry.kind === 'INVALIDATION' &&
        entry.claimId === input.claimId &&
        (entry.objectRevision > input.objectRevision ||
          entry.claimRevision > input.claimRevision),
    )
    evidence.state.freshness = invalidatedAfterStart ? 'STALE' : 'CURRENT'

    if (/sorryAx/.test(evidence.axiomAuditOutput)) {
      evidence.state.trust = 'SORRY_DEPENDENT'
      evidence.state.truth = 'SUPPORTED'
    } else {
      evidence.state.truth = input.semanticReviewed ? 'PROVED' : 'SUPPORTED'
    }
    return { jobId, evidence }
  } finally {
    jobs.delete(jobId)
  }
}

function ledgerPath(root: string): string {
  return path.join(root, '.mathscope', 'ledger.jsonl')
}

export async function appendLedger(root: string, entry: LedgerEntry): Promise<void> {
  const dir = path.join(root, '.mathscope')
  await mkdir(dir, { recursive: true })
  await appendFile(ledgerPath(root), JSON.stringify(entry) + '\n', 'utf8')
}

export async function listLedger(root: string): Promise<LedgerEntry[]> {
  const file = ledgerPath(root)
  if (!(await exists(file))) return []
  const text = await readFile(file, 'utf8')
  return text
    .split('\n')
    .filter(Boolean)
    .map((line) => JSON.parse(line) as LedgerEntry)
}

export async function invalidateClaim(
  root: string,
  claimId: string,
  objectRevision: number,
  claimRevision: number,
  reason: string,
): Promise<InvalidationRecord> {
  const entry: InvalidationRecord = {
    id: randomUUID(),
    createdAt: new Date().toISOString(),
    kind: 'INVALIDATION',
    claimId,
    objectRevision,
    claimRevision,
    reason,
  }
  await appendLedger(root, entry)
  return entry
}

export async function readWorkspaceText(root: string, relativePath: string): Promise<string> {
  return await readFile(safeResolve(root, relativePath), 'utf8')
}

export async function writeWorkspaceText(
  root: string,
  relativePath: string,
  text: string,
): Promise<void> {
  const full = safeResolve(root, relativePath)
  await mkdir(path.dirname(full), { recursive: true })
  await writeFile(full, text, 'utf8')
}
