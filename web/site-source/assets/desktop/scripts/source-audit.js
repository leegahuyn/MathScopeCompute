import { readFile, access } from 'node:fs/promises'
import { constants as fsConstants } from 'node:fs'
import path from 'node:path'
import process from 'node:process'

const root = process.cwd()

async function text(relativePath) {
  return await readFile(path.join(root, relativePath), 'utf8')
}

async function exists(relativePath) {
  try {
    await access(path.join(root, relativePath), fsConstants.F_OK)
    return true
  } catch {
    return false
  }
}

const [main, preload, lean, app, pkg, toolchain, lakefile] = await Promise.all([
  text('src/electron/main.ts'),
  text('src/electron/preload.ts'),
  text('src/electron/lean.ts'),
  text('src/renderer/App.tsx'),
  text('package.json'),
  text('lean-demo/lean-toolchain'),
  text('lean-demo/lakefile.toml'),
])

const checks = [
  ['Electron sandbox + contextIsolation + no nodeIntegration', main.includes('sandbox: true') && main.includes('contextIsolation: true') && main.includes('nodeIntegration: false')],
  ['trusted renderer origin validation', main.includes('isTrustedRendererUrl') && main.includes('assertTrustedSender')],
  ['workspace trust gate before writes/execution', main.includes('requireTrustedWorkspace') && app.includes('workspaceTrusted')],
  ['preload exposes a narrow bridge, not raw ipcRenderer', preload.includes("contextBridge.exposeInMainWorld('mathscope'") && !preload.includes('ipcRenderer:')],
  ['Lean LSP uses lake serve', lean.includes("spawn('lake', ['serve']")],
  ['prepare runs lake update + Mathlib cache download', lean.includes("['update']") && lean.includes("['exe', 'cache', 'get']")],
  ['final verifier hashes source/environment/dependency lock', lean.includes('sourceHashBefore') && lean.includes('environmentHash') && lean.includes('dependencyLockHash')],
  ['final verifier performs axiom audit', lean.includes('#print axioms') && lean.includes('SORRY_DEPENDENT')],
  ['verification cancellation kills process trees', lean.includes('terminateProcessTree') && lean.includes('taskkill')],
  ['STALE invalidation is revision-based', lean.includes('invalidatedAfterStart') && app.includes('invalidatedByRevision')],
  ['append-only JSONL ledger', lean.includes('appendFile') && lean.includes('ledger.jsonl')],
  ['C-014 Lean module exists', await exists('lean-demo/MathScope/Claims/C014.lean')],
  ['MathScope Lean library root exists', await exists('lean-demo/MathScope.lean')],
  ['lean-toolchain is pinned', toolchain.trim().startsWith('leanprover/lean4:')],
  ['mathlib dependency is pinned to a revision', /rev\s*=\s*"[0-9a-f]{40}"/.test(lakefile)],
  ['package check command includes this audit', pkg.includes('npm run audit')],
]

let failures = 0
for (const [label, pass] of checks) {
  if (!pass) failures += 1
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${label}`)
}

if (failures > 0) {
  console.error(`\nMathScope source audit failed: ${failures} invariant(s) did not hold.`)
  process.exit(1)
}

console.log(`\nMathScope source audit passed: ${checks.length}/${checks.length} invariants.`)
