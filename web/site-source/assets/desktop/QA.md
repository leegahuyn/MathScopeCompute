# MathScope Desktop v0.2.1.1 — Source QA

Generated: 2026-10-06T12:53:24.662Z

## Static source gates

- PASS — Electron renderer sandbox
- PASS — Trusted renderer URL validation
- PASS — Workspace trust gate
- PASS — Narrow preload bridge
- PASS — Environment Doctor
- PASS — Explicit update + Mathlib cache
- PASS — Lean LSP via lake serve
- PASS — Monaco diagnostics
- PASS — Process-tree cancellation
- PASS — Source/environment/dependency hashes
- PASS — Axiom audit + sorryAx downgrade
- PASS — Append-only ledger
- PASS — Revision-based STALE
- PASS — Pinned demo Mathlib revision
- PASS — Lean library root present
- PASS — C-014 source present
- PASS — Bootstrap includes npm check
- PASS — Static build script exposed
- PASS — Local source audit script
- PASS — Workspace explicit trust gate
- PASS — Trusted renderer origin validation

## Implemented acceptance path

Electron shell → Environment Doctor → narrow preload API → `lake serve` LSP →
C-014 editor diagnostics → isolated final verifier → EvidenceRecord → STALE regression.

## Security and trust boundary

- Renderer: `nodeIntegration=false`, `contextIsolation=true`, `sandbox=true`, `webSecurity=true`.
- IPC sender origin is validated.
- Renderer never receives raw `ipcRenderer`, `fs`, `child_process`, or shell access.
- A selected Lean workspace must be explicitly trusted before writes or Lean/Lake execution.
- Prepare is explicit and runs `lake update` followed by `lake exe cache get`.
- Cancellation/timeout attempts to terminate the whole spawned process tree.
- Navigation and new-window creation are restricted.

## Proof-evidence boundary

FORMAL evidence requires:
1. dependency lock present;
2. `lake build` success;
3. `lake env lean MathScope/Claims/C014.lean` success;
4. axiom audit success;
5. unchanged source hash during verification.

If `sorryAx` appears, trust becomes `SORRY_DEPENDENT`.
If the source or a higher object/claim revision changes, the result is retained as history but is not allowed to masquerade as CURRENT evidence.

## Demo pin

- Mathlib: `b78b57f2047c2f441a7ce779a951cd9db0258a6d`
- Lean: `leanprover/lean4:v4.34.0-rc2`
- Claim: `MathScope.Claims.C014.c014_slice_radius`

## Local runtime gate still required

This hosted build can distribute and audit the source, but it cannot execute the user's local Windows Electron process or local Lean toolchain.

Native acceptance requires the user machine to run:

```powershell
npm install
npm run check
npm run dev
```

Then in MathScope:
1. choose `lean-demo`;
2. trust the workspace;
3. run Environment Doctor;
4. Prepare workspace if the manifest is missing;
5. Start LSP;
6. confirm diagnostics;
7. Verify C-014;
8. run STALE regression;
9. confirm old FORMAL evidence remains in `.mathscope/ledger.jsonl`.

Until that local runtime passes, status is **source-complete vertical slice, native-runtime acceptance pending**.

## One-command Windows native acceptance

A helper is published at:

`https://cdn.websitepublisher.ai/custom/wid29770/desktop/native-acceptance-powershell.txt`

It checks Node/npm/Git/Elan/Lean/Lake, downloads the source kit when missing, runs `npm run check`, prepares Mathlib, builds the pinned Lean target, directly elaborates C-014, and performs an axiom audit. It deliberately does not mark the UI-level STALE regression as passed; that final UI workflow still needs to be exercised in the local Electron app.
