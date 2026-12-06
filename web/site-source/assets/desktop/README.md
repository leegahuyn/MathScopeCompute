# MathScope Desktop v0.2.1.1 — Local-first Lean vertical slice

This source kit implements the selected product path:

Electron shell → Environment Doctor → narrow preload API → `lake serve` LSP →
C-014 diagnostics → isolated final verifier → EvidenceRecord → STALE regression.

## First run

Recommended: Node 22.12+.

1. `npm install`
2. `npm run check` — TypeScript + Vite/Electron build check.
3. `npm run dev`
4. Choose the included `lean-demo` workspace.
5. Run Environment Doctor.
6. Prepare workspace (**update + cache**) if `lake-manifest.json` is missing. This explicitly runs:
   - `lake update`
   - `lake exe cache get`
7. Start LSP.
8. Edit and save C-014.
9. Check semantic review only after the natural-language ↔ formal statement correspondence has been reviewed.
10. Verify C-014.
11. Bump object revision to append a STALE invalidation while preserving proof history.

## Security boundary

The renderer has:
- `nodeIntegration=false`
- `contextIsolation=true`
- `sandbox=true`
- `webSecurity=true`
- no raw `ipcRenderer`, `child_process`, `fs`, or shell access

The preload exposes one narrow typed method per capability. Electron main validates the IPC sender/origin, constrains paths to the selected workspace, denies renderer permission requests, owns Lean subprocesses, and owns the append-only evidence ledger.

## Lean runtime

Editor feedback:
```
lake serve
```

Final verification:
```
lake build
lake env lean MathScope/Claims/C014.lean
```

Axiom audit:
```lean
import MathScope.Claims.C014
#print axioms MathScope.Claims.C014.c014_slice_radius
```

A successful Lean run yields `Evidence=FORMAL`.
`Truth=PROVED` additionally requires semantic review.
If `sorryAx` appears in the axiom audit, trust is downgraded to `SORRY_DEPENDENT`.

## Freshness / stale safety

Object and claim revisions are stored in the ledger. If a later invalidation has a higher object or claim revision, old proof evidence remains visible but is derived as `STALE`. A verification that finishes after a revision bump is also issued as stale rather than overwriting current evidence.

If the source file changes while a verification job is running, the result is preserved as run history but is not promoted to formal evidence.

## Toolchain snapshot

The demo is pinned to the Mathlib commit observed during this build session:
`b78b57f2047c2f441a7ce779a951cd9db0258a6d`

Matching Lean toolchain:
`leanprover/lean4:v4.34.0-rc2`

The explicit prepare action creates `lake-manifest.json`; its content is included in the dependency-lock hash used by verification.
\n## Lake library root\n\n`lean-demo/MathScope.lean` imports `MathScope.Claims.C014`, so the `MathScope` default Lake target includes the C-014 vertical slice during `lake build`.\n
## Source audit

`npm run check` now performs three gates in order:
1. TypeScript typecheck
2. Vite + Electron build
3. MathScope source invariant audit (`scripts/source-audit.js`)

The audit checks the sandbox/trusted-origin boundary, narrow preload API, workspace trust gate, `lake serve` LSP path, update+cache preparation, verification hashes, axiom audit, process-tree cancellation, append-only ledger, revision-based STALE semantics, pinned Mathlib/toolchain, and C-014 library inclusion.
