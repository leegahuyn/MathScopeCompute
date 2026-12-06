import Editor, { type BeforeMount, type OnMount } from '@monaco-editor/react'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type {
  ClaimState,
  DoctorReport,
  LeanDiagnostic,
  LedgerEntry,
  VerificationEvidence,
  VerifyEvent,
} from '../shared/contracts'

const FILE = 'MathScope/Claims/C014.lean'
const MODULE = 'MathScope.Claims.C014'
const DECLARATION = 'c014_slice_radius'
const CLAIM_ID = 'C-014'

const DEFAULT_SOURCE = `import Mathlib

namespace MathScope.Claims.C014

theorem c014_slice_radius
    (x1 x2 x3 x4 c : ℝ)
    (hSphere : x1^2 + x2^2 + x3^2 + x4^2 = 1)
    (hSlice : x4 = c) :
    x1^2 + x2^2 + x3^2 = 1 - c^2 := by
  subst x4
  nlinarith [hSphere]

end MathScope.Claims.C014
`

function byTime(a: { createdAt: string }, b: { createdAt: string }) {
  return new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime()
}

function deriveClaimState(entries: LedgerEntry[]): ClaimState {
  const relevant = entries.filter((entry) => entry.claimId === CLAIM_ID)
  const proofs = relevant
    .filter((entry): entry is VerificationEvidence => entry.kind === 'FORMAL_VERIFICATION')
    .sort(byTime)
  const invalidations = relevant
    .filter((entry) => entry.kind === 'INVALIDATION')
    .sort(byTime)
  const proof = proofs.at(-1)
  const invalidation = invalidations.at(-1)

  if (!proof) {
    return {
      truth: 'OPEN',
      evidence: 'NONE',
      run: 'IDLE',
      freshness: invalidation ? 'STALE' : 'CURRENT',
      trust: 'UNCONDITIONAL',
    }
  }

  const invalidatedByRevision = invalidation
    ? invalidation.objectRevision > proof.objectRevision ||
      invalidation.claimRevision > proof.claimRevision
    : false
  return {
    ...proof.state,
    freshness: invalidatedByRevision ? 'STALE' : proof.state.freshness,
  }
}

function statusClass(status: string) {
  if (['pass', 'PROVED', 'FORMAL', 'SUCCESS', 'CURRENT', 'UNCONDITIONAL'].includes(status)) return 'ok'
  if (['warn', 'SUPPORTED', 'STALE', 'TIMEOUT', 'CANCELLED'].includes(status)) return 'warn'
  if (['fail', 'ERROR', 'REFUTED'].includes(status)) return 'bad'
  return ''
}

function App() {
  const [doctor, setDoctor] = useState<DoctorReport | null>(null)
  const [source, setSource] = useState(DEFAULT_SOURCE)
  const [workspaceRoot, setWorkspaceRoot] = useState<string | null>(null)
  const [workspaceTrusted, setWorkspaceTrusted] = useState(false)
  const [diagnostics, setDiagnostics] = useState<LeanDiagnostic[]>([])
  const [lspStatus, setLspStatus] = useState('stopped')
  const [lspSession, setLspSession] = useState<string | null>(null)
  const [semanticReviewed, setSemanticReviewed] = useState(false)
  const [objectRevision, setObjectRevision] = useState(1)
  const [claimRevision, setClaimRevision] = useState(1)
  const [ledger, setLedger] = useState<LedgerEntry[]>([])
  const [verifyJobId, setVerifyJobId] = useState<string | null>(null)
  const verifyJobIdRef = useRef<string | null>(null)
  const [verifyMessage, setVerifyMessage] = useState('No verification run yet.')
  const [prepareMessage, setPrepareMessage] = useState('')
  const monacoRef = useRef<any>(null)
  const editorRef = useRef<any>(null)
  const changeTimer = useRef<number | null>(null)

  const claimState = useMemo(() => deriveClaimState(ledger), [ledger])

  const refreshDoctor = useCallback(async () => {
    const report = await window.mathscope.doctor()
    setDoctor(report)
    setWorkspaceRoot(report.workspaceRoot)
  }, [])

  const refreshLedger = useCallback(async () => {
    try {
      const entries = await window.mathscope.ledger.list()
      setLedger(entries)
      const objectRevisions = entries.map((entry) => entry.objectRevision)
      const claimRevisions = entries.map((entry) => entry.claimRevision)
      if (objectRevisions.length) setObjectRevision(Math.max(1, ...objectRevisions))
      if (claimRevisions.length) setClaimRevision(Math.max(1, ...claimRevisions))
    } catch {
      setLedger([])
    }
  }, [])

  useEffect(() => {
    void refreshDoctor()
  }, [refreshDoctor])

  useEffect(() => {
    const offLsp = window.mathscope.lsp.onEvent((event) => {
      if (lspSession && event.sessionId !== lspSession) return
      if (event.type === 'status') setLspStatus(event.status ?? 'unknown')
      if (event.type === 'diagnostics') setDiagnostics(event.diagnostics ?? [])
      if (event.type === 'stderr' && event.text) {
        setVerifyMessage((current) => current + '\n[LSP] ' + event.text)
      }
    })

    const offVerify = window.mathscope.verify.onEvent((event: VerifyEvent) => {
      if (event.jobId !== verifyJobIdRef.current) return
      verifyJobIdRef.current = null
      setVerifyJobId(null)
      if (event.type === 'completed' && event.result) {
        const evidence = event.result.evidence
        setVerifyMessage(
          [
            `Run: ${evidence.state.run}`,
            `Truth: ${evidence.state.truth}`,
            `Evidence: ${evidence.state.evidence}`,
            `Freshness: ${evidence.state.freshness}`,
            `Source hash: ${evidence.sourceHash}`,
            `Environment hash: ${evidence.environmentHash}`,
            `Dependency lock: ${evidence.dependencyLockHash}`,
            evidence.axiomAuditOutput ? `Axiom audit:\n${evidence.axiomAuditOutput}` : '',
            evidence.stderr ? `stderr:\n${evidence.stderr}` : '',
          ]
            .filter(Boolean)
            .join('\n'),
        )
        void refreshLedger()
      } else {
        setVerifyMessage(event.error ?? 'Verification failed before producing evidence.')
      }
    })

    return () => {
      offLsp()
      offVerify()
    }
  }, [lspSession, refreshLedger])

  useEffect(() => {
    const monaco = monacoRef.current
    const editor = editorRef.current
    const model = editor?.getModel?.()
    if (!monaco || !model) return
    const markers = diagnostics.map((d) => ({
      startLineNumber: d.range.start.line + 1,
      startColumn: d.range.start.character + 1,
      endLineNumber: d.range.end.line + 1,
      endColumn: d.range.end.character + 1,
      message: d.message,
      severity:
        d.severity === 1
          ? monaco.MarkerSeverity.Error
          : d.severity === 2
            ? monaco.MarkerSeverity.Warning
            : d.severity === 3
              ? monaco.MarkerSeverity.Info
              : monaco.MarkerSeverity.Hint,
      source: d.source ?? 'lean4',
    }))
    monaco.editor.setModelMarkers(model, 'lean4', markers)
  }, [diagnostics])

  const configureLeanLanguage: BeforeMount = (monaco) => {
    monacoRef.current = monaco
    if (!monaco.languages.getLanguages().some((x: any) => x.id === 'lean4')) {
      monaco.languages.register({ id: 'lean4' })
      monaco.languages.setMonarchTokensProvider('lean4', {
        keywords: [
          'theorem',
          'lemma',
          'example',
          'def',
          'namespace',
          'end',
          'by',
          'import',
          'where',
          'have',
          'show',
          'from',
          'let',
          'in',
        ],
        tokenizer: {
          root: [
            [/--.*$/, 'comment'],
            [/\/\-[\s\S]*?\-\//, 'comment'],
            [/".*?"/, 'string'],
            [/[a-zA-Z_][\w']*/, { cases: { '@keywords': 'keyword', '@default': 'identifier' } }],
            [/\d+(\.\d+)?/, 'number'],
            [/[=:→←↔∧∨¬∀∃⊢+\-*\/^<>≤≥]+/, 'operator'],
          ],
        },
      })
    }
  }

  const onMount: OnMount = (editor, monaco) => {
    editorRef.current = editor
    monacoRef.current = monaco
  }

  async function chooseWorkspace() {
    const root = await window.mathscope.workspace.choose()
    if (!root) return
    setWorkspaceRoot(root)
    setWorkspaceTrusted(false)
    setLspSession(null)
    setLspStatus('stopped')
    setDiagnostics([])
    await window.mathscope.workspace.trust(false)
    await refreshDoctor()
    try {
      setSource(await window.mathscope.workspace.readText(FILE))
    } catch {
      setSource(DEFAULT_SOURCE)
    }
    await refreshLedger()
  }

  async function setWorkspaceTrust(value: boolean) {
    await window.mathscope.workspace.trust(value)
    setWorkspaceTrusted(value)
  }

  async function prepareWorkspace() {
    if (!window.confirm('Prepare this workspace with “lake update” and “lake exe cache get”? This explicit action may let Elan install the pinned Lean toolchain and may download Mathlib dependencies/prebuilt artifacts.')) {
      return
    }
    setPrepareMessage('Running lake update…')
    const result = await window.mathscope.workspace.prepare()
    setPrepareMessage(
      result.exitCode === 0
        ? 'Workspace prepared: lake update + mathlib cache download completed.'
        : `Workspace preparation failed.\n${result.stderr || result.stdout}`,
    )
    await refreshDoctor()
  }

  async function startLsp() {
    const result = await window.mathscope.lsp.start()
    setLspSession(result.sessionId)
    setLspStatus('starting')
    await window.mathscope.lsp.open(FILE, source)
  }

  async function stopLsp() {
    await window.mathscope.lsp.stop()
    setLspStatus('stopped')
    setLspSession(null)
  }

  function onSourceChange(next: string | undefined) {
    const text = next ?? ''
    setSource(text)
    if (!lspSession) return
    if (changeTimer.current) window.clearTimeout(changeTimer.current)
    changeTimer.current = window.setTimeout(() => {
      void window.mathscope.lsp.change(FILE, text)
    }, 180)
  }

  async function saveSource() {
    await window.mathscope.workspace.writeText(FILE, source)
    setVerifyMessage('Saved current editor buffer to the Lean workspace.')
  }

  async function startVerification() {
    await saveSource()
    const started = await window.mathscope.verify.start({
      claimId: CLAIM_ID,
      claimRevision,
      objectRevision,
      relativeFile: FILE,
      moduleName: MODULE,
      declarationName: DECLARATION,
      semanticReviewed,
    })
    verifyJobIdRef.current = started.jobId
    setVerifyJobId(started.jobId)
    setVerifyMessage(`Verification job ${started.jobId} started. It runs outside the renderer.`)
  }

  async function cancelVerification() {
    if (!verifyJobId) return
    await window.mathscope.verify.cancel(verifyJobId)
    setVerifyMessage(`Cancellation requested for ${verifyJobId}.`)
  }

  async function staleRegression() {
    const nextRevision = objectRevision + 1
    const nextClaimRevision = claimRevision + 1
    setObjectRevision(nextRevision)
    setClaimRevision(nextClaimRevision)
    await window.mathscope.ledger.invalidate(
      CLAIM_ID,
      nextRevision,
      nextClaimRevision,
      'Regression test: source object definition revision changed after formal evidence.',
    )
    await refreshLedger()
  }

  const proofHistory = ledger
    .filter((entry): entry is VerificationEvidence => entry.kind === 'FORMAL_VERIFICATION')
    .sort((a, b) => byTime(b, a))

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <div className="brand">MATHSCOPE</div>
          <div className="subtitle">LOCAL-FIRST DESKTOP · Electron + Lean 4 + mathlib + Lake + LSP</div>
        </div>
        <div className="revision-strip">
          <span>Object r{objectRevision}</span>
          <span>Claim r{claimRevision}</span>
          <span>LSP {lspStatus}</span>
        </div>
      </header>

      <main className="workspace">
        <aside className="left-rail">
          <section className="panel">
            <div className="panel-title">Environment Doctor</div>
            <div className="actions">
              <button onClick={chooseWorkspace}>Choose workspace</button>
              <button onClick={() => void refreshDoctor()}>Re-check</button>
            </div>
            <div className="workspace-path">{workspaceRoot ?? 'No workspace selected'}</div>
            <label className="checkline trust-gate">
              <input
                type="checkbox"
                disabled={!workspaceRoot}
                checked={workspaceTrusted}
                onChange={(e) => void setWorkspaceTrust(e.target.checked)}
              />
              I trust this local Lean workspace. Lean/Lake projects can execute metaprogram and build code on this computer.
            </label>
            <div className="doctor-list">
              {(doctor?.checks ?? []).map((check) => (
                <div className="doctor-row" key={check.id}>
                  <span className={`lamp ${check.status}`} />
                  <div>
                    <strong>{check.label}</strong>
                    <div>{check.detail}</div>
                  </div>
                </div>
              ))}
            </div>
            <button className="full" disabled={!workspaceRoot || !workspaceTrusted} onClick={prepareWorkspace}>
              Prepare workspace (update + cache)
            </button>
            {prepareMessage ? <pre className="mini-log">{prepareMessage}</pre> : null}
          </section>

          <section className="panel">
            <div className="panel-title">Claim C-014</div>
            <div className="formula">
              Σᵢ₌₁⁴xᵢ² = 1 ∧ x₄ = c ⇒ x₁²+x₂²+x₃² = 1−c²
            </div>
            <label className="checkline">
              <input
                type="checkbox"
                checked={semanticReviewed}
                onChange={(e) => setSemanticReviewed(e.target.checked)}
              />
              natural-language ↔ formal semantic review complete
            </label>
            <div className="state-grid">
              {Object.entries(claimState).map(([key, value]) => (
                <div className="state-cell" key={key}>
                  <span>{key}</span>
                  <strong className={statusClass(String(value))}>{value}</strong>
                </div>
              ))}
            </div>
            <button className="full stale" onClick={staleRegression} disabled={!workspaceRoot || !workspaceTrusted}>
              Bump object revision → append STALE invalidation
            </button>
          </section>
        </aside>

        <section className="center">
          <div className="panel editor-panel">
            <div className="editor-toolbar">
              <div>
                <strong>{FILE}</strong>
                <span className="muted"> · editor diagnostics via lake serve</span>
              </div>
              <div className="actions">
                <button disabled={!workspaceRoot || !workspaceTrusted || Boolean(lspSession)} onClick={startLsp}>
                  Start LSP
                </button>
                <button disabled={!lspSession} onClick={stopLsp}>
                  Stop LSP
                </button>
                <button disabled={!workspaceRoot || !workspaceTrusted} onClick={saveSource}>
                  Save
                </button>
              </div>
            </div>
            <div className="editor">
              <Editor
                height="100%"
                value={source}
                language="lean4"
                theme="vs-dark"
                beforeMount={configureLeanLanguage}
                onMount={onMount}
                onChange={onSourceChange}
                options={{
                  minimap: { enabled: false },
                  fontSize: 14,
                  lineNumbersMinChars: 3,
                  scrollBeyondLastLine: false,
                  automaticLayout: true,
                  wordWrap: 'on',
                  tabSize: 2,
                }}
              />
            </div>
          </div>

          <div className="panel diagnostics">
            <div className="panel-title">Lean diagnostics</div>
            {diagnostics.length === 0 ? (
              <div className="empty">No diagnostics received for this buffer yet.</div>
            ) : (
              diagnostics.map((d, index) => (
                <div className="diagnostic" key={index}>
                  <strong>{d.severity === 1 ? 'ERROR' : d.severity === 2 ? 'WARNING' : 'INFO'}</strong>
                  <span>
                    L{d.range.start.line + 1}:{d.range.start.character + 1} · {d.message}
                  </span>
                </div>
              ))
            )}
          </div>
        </section>

        <aside className="right-rail">
          <section className="panel">
            <div className="panel-title">Isolated Final Verifier</div>
            <p>
              The renderer cannot spawn Lean. Main-process verification locks the saved source,
              dependency manifest and environment hashes, then runs <code>lake build</code> and
              <code>lake env lean</code>.
            </p>
            <div className="actions">
              <button
                className="primary"
                disabled={!workspaceRoot || !workspaceTrusted || Boolean(verifyJobId)}
                onClick={startVerification}
              >
                Verify C-014
              </button>
              <button disabled={!verifyJobId} onClick={cancelVerification}>
                Cancel
              </button>
            </div>
            <pre className="verify-log">{verifyMessage}</pre>
          </section>

          <section className="panel">
            <div className="panel-title">Evidence Ledger</div>
            <div className="ledger-meta">
              append-only · .mathscope/ledger.jsonl · {ledger.length} records
            </div>
            <div className="ledger-list">
              {[...ledger].reverse().slice(0, 12).map((entry) => (
                <div className="ledger-row" key={entry.id}>
                  <strong>{entry.kind}</strong>
                  <span>{new Date(entry.createdAt).toLocaleString()}</span>
                  {entry.kind === 'FORMAL_VERIFICATION' ? (
                    <>
                      <span>
                        {entry.state.run} · {entry.state.evidence} · {entry.state.truth}
                      </span>
                      <code>{entry.sourceHash.slice(0, 14)}…</code>
                    </>
                  ) : (
                    <span>{entry.reason}</span>
                  )}
                </div>
              ))}
            </div>
          </section>

          <section className="panel">
            <div className="panel-title">Latest proof artifacts</div>
            {proofHistory.length === 0 ? (
              <div className="empty">No formal verification history yet.</div>
            ) : (
              proofHistory.slice(0, 3).map((proof) => (
                <div className="artifact" key={proof.id}>
                  <strong>{proof.claimId}</strong>
                  <span>{proof.state.evidence}</span>
                  <code>src {proof.sourceHash.slice(0, 12)}…</code>
                  <code>env {proof.environmentHash.slice(0, 12)}…</code>
                  <code>lock {proof.dependencyLockHash.slice(0, 12)}…</code>
                </div>
              ))
            )}
          </section>
        </aside>
      </main>
    </div>
  )
}

export default App
