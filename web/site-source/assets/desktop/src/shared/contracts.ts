export type CheckStatus = 'pass' | 'warn' | 'fail'

export interface DoctorCheck {
  id: string
  label: string
  status: CheckStatus
  detail: string
}

export interface DoctorReport {
  workspaceRoot: string | null
  generatedAt: string
  checks: DoctorCheck[]
}

export type TruthStatus = 'OPEN' | 'SUPPORTED' | 'PROVED' | 'REFUTED'
export type EvidenceGrade =
  | 'NONE'
  | 'ESTIMATED'
  | 'EXACT_FINITE'
  | 'FORMAL'
  | 'REVIEWED'
  | 'COUNTEREXAMPLE'
export type RunStatus =
  | 'IDLE'
  | 'QUEUED'
  | 'RUNNING'
  | 'SUCCESS'
  | 'ERROR'
  | 'TIMEOUT'
  | 'CANCELLED'
export type Freshness = 'CURRENT' | 'STALE'
export type TrustContext =
  | 'UNCONDITIONAL'
  | 'ASSUMPTION_DEPENDENT'
  | 'USER_AXIOM'
  | 'SORRY_DEPENDENT'

export interface ClaimState {
  truth: TruthStatus
  evidence: EvidenceGrade
  run: RunStatus
  freshness: Freshness
  trust: TrustContext
}

export interface LeanDiagnostic {
  message: string
  severity?: number
  range: {
    start: { line: number; character: number }
    end: { line: number; character: number }
  }
  source?: string
  code?: string | number
}

export interface LspEvent {
  sessionId: string
  type: 'status' | 'diagnostics' | 'stderr'
  status?: string
  uri?: string
  diagnostics?: LeanDiagnostic[]
  text?: string
}

export interface VerifyClaimInput {
  claimId: string
  claimRevision: number
  objectRevision: number
  relativeFile: string
  moduleName: string
  declarationName: string
  semanticReviewed: boolean
}

export interface VerificationEvidence {
  id: string
  createdAt: string
  kind: 'FORMAL_VERIFICATION'
  claimId: string
  claimRevision: number
  objectRevision: number
  statement: string
  state: ClaimState
  sourceHash: string
  environmentHash: string
  dependencyLockHash: string
  command: string[]
  exitCode: number | null
  stdout: string
  stderr: string
  axiomAuditOutput: string
  discardedAsStaleResult: boolean
}

export interface InvalidationRecord {
  id: string
  createdAt: string
  kind: 'INVALIDATION'
  claimId: string
  objectRevision: number
  claimRevision: number
  reason: string
}

export type LedgerEntry = VerificationEvidence | InvalidationRecord

export interface VerifyResult {
  jobId: string
  evidence: VerificationEvidence
}

export interface VerifyEvent {
  jobId: string
  type: 'completed' | 'failed'
  result?: VerifyResult
  error?: string
}

export interface WorkspaceApi {
  choose(): Promise<string | null>
  trust(value: boolean): Promise<void>
  readText(relativePath: string): Promise<string>
  writeText(relativePath: string, text: string): Promise<void>
  prepare(): Promise<{ exitCode: number | null; stdout: string; stderr: string; timedOut: boolean }>
}

export interface MathScopeApi {
  doctor(): Promise<DoctorReport>
  workspace: WorkspaceApi
  lsp: {
    start(): Promise<{ sessionId: string }>
    stop(): Promise<void>
    open(relativePath: string, text: string): Promise<void>
    change(relativePath: string, text: string): Promise<void>
    onEvent(callback: (event: LspEvent) => void): () => void
  }
  verify: {
    start(input: VerifyClaimInput): Promise<{ jobId: string }>
    cancel(jobId: string): Promise<void>
    onEvent(callback: (event: VerifyEvent) => void): () => void
  }
  ledger: {
    list(): Promise<LedgerEntry[]>
    invalidate(
      claimId: string,
      objectRevision: number,
      claimRevision: number,
      reason: string,
    ): Promise<InvalidationRecord>
  }
}
