# Formal verification: source, scope, and reproduction

MathScopeCompute includes Lean source, pinned verification scripts, and archived
compiler reports. This guide identifies what those artifacts establish and gives
independent researchers entry points for checking them again. A numerical
experiment, a source hash match, a saved compiler report, and a new Lean run are
different forms of evidence.

This inventory was reviewed against repository commit
`50e3a6262faf0b4844356ce06af6fb28d83afcf8`. The documentation audit on
**2026-12-06 (Asia/Seoul)** performed the static and JavaScript checks listed
below. **Lean was unavailable in that audit environment; no new Lean compilation
or new proof receipt is claimed here.** Existing evidence files were preserved.

## 1. Source and evidence index

All paths below are relative to the repository root. Read the printed theorem
type and its hypotheses before using any reported result in another argument.

| Component | Actual source | Scope and recorded evidence |
| --- | --- | --- |
| Golden algebra | [`formal/GoldenAlgebra.lean`](../formal/GoldenAlgebra.lean) | Three identities in a commutative ring, under the explicitly supplied properties of an operator `D`. The fixed claim, assumptions, and exclusions are in [`golden-manifest.json`](../formal/golden-manifest.json); [`replay.py`](../formal/replay.py) checks the exact package and starts a new Lean process. |
| M0 foundations | [`mathscope-m0/lean/MathScope/M0`](../research-ide/mathscope-m0/lean/MathScope/M0) | Fixed integer matrix identities; implications about a supplied real spectral gap; a separate module with named custom assumptions. [`lean-validation.json`](../research-ide/mathscope-m0/evidence/lean-validation.json) records six modules and eight audited targets with status `KERNEL_CHECKED_WITH_EXPLICIT_SCOPES`. See the detailed [M0 notes](../research-ide/mathscope-m0/docs/lean-notes.md). |
| M1 arithmetic | [`mathscope-m1/arithmetic/lean/MathScope/M1/Arithmetic`](../research-ide/mathscope-m1/arithmetic/lean/MathScope/M1/Arithmetic) | Algebraic contraction and Frobenius identities, restricted families, exact prime and precision statements, and finite fixtures. [`lean-audit.json`](../research-ide/mathscope-m1/arithmetic/evidence/lean-audit.json) records `KERNEL_CHECKED_EXPLICIT_SCOPES`. Geometric comparison theorems cited as references are not thereby imported into Lean. |
| M1 gauge | [`mathscope-m1/gauge/lean/MathScope/M1/Gauge`](../research-ide/mathscope-m1/gauge/lean/MathScope/M1/Gauge) | Fixed SU3/G2 matrix and holonomy calculations; transport cancellation under group laws; quantified spectrum/projection implications. [`lean-audit.json`](../research-ide/mathscope-m1/gauge/lean/lean-audit.json) records `KERNEL_CHECKED_FIXED_FINITE_AND_CONDITIONAL_SOURCES`. |
| M1 Navier components | [`mathscope-m1/navier/lean/MathScope/Navier`](../research-ide/mathscope-m1/navier/lean/MathScope/Navier) | Project finite/analytic declarations and adapters to selected upstream declarations. [`lean-validation.json`](../research-ide/mathscope-m1/navier/evidence/lean-validation.json) records `KERNEL_CHECKED_COMPONENTS`; its explicit scope excludes the full original proof and the original main Comparator targets. |
| P8 finite consumers | [`mathscope-m3/p8/lean`](../research-ide/mathscope-m3/p8/lean) | Twelve named consumer targets using exact finite data and printed algebraic hypotheses. [`lean-release.json`](../research-ide/mathscope-m3/p8/evidence/lean-release.json) is a `RECORDED_CI_AUDIT` containing a `KERNEL_CHECKED_FINITE_SCOPES` report. The separate [conditional release](../research-ide/mathscope-m3/p8/evidence/conditional-lean-release.json) has a different proof grade. |
| M3 real finite spectral bridge | [`RealSpectralBridge.lean`](../research-ide/mathscope-m3/gauge/lean/RealSpectralBridge.lean) | Eight named real-valued finite spectral targets with explicit positivity, time, weight, ratio, and model hypotheses. [`real-lean-release.json`](../research-ide/mathscope-m3/gauge/evidence/real-lean-release.json) is a `RECORDED_CI_SOURCE_MATCH` containing a `KERNEL_CHECKED_REAL_FINITE_SCOPES` report. |
| Original upstream Navier–Stokes validation | [`tools/ns-original-ci`](../tools/ns-original-ci) | A separate pinned checkout of upstream source, full default build, and protected Comparator verification. The [runner documentation](../tools/ns-original-ci/README.md) defines the distinct gates. Its existence is not evidence that either gate passed in a new run. |

### Golden algebra: the precise mathematical boundary

The namespace is `MathScope.GoldenElliptic`. For a commutative ring, the source
defines `residual D lam u := -(D u) + lam * u - u ^ 3` and proves:

- `exact_perturbation`: the exact cubic expansion after replacing `u` by
  `u + t * v`, assuming `D (u + t * v) = D u + t * D v`.
- `constant_one_stationary`: `residual D 1 1 = 0`, assuming `D 1 = 0`.
- `constant_one_linear_coefficient`: the corresponding coefficient is
  `-(D v) - 2 * v`.

The source imports Lean's core commutative-ring solver. Its certificate is checked
through ordinary Lean expressions and kernel reduction. These declarations do
not construct a Laplacian on a torus, a function space, a differentiability
theorem, a PDE solution, a spectral theorem, or a Fredholm/index result. Those
interpretations require additional definitions and proofs.

### Finite results and their limits

P8 includes an enumeration of `y² = x³ − x` over F5 with an explicit one-point
projective completion, an integer `2 × 2` trace recurrence, bounded residue
reconstruction, finite variable regrouping, and a truncated Euler-series
identity. Its companion-matrix example is a polynomial model; no crystalline or
prismatic Frobenius identification is proved. Its finite Euler prefix has no
analytic tail certificate. The [P8 package notes](../research-ide/mathscope-m3/p8/lean/README.md)
describe each boundary.

The real spectral bridge proves inequalities for the declared finite model and
cutoff. For example, `finite_weighted_exp_envelope` assumes a positive gap,
nonnegative time, weights, and excess energies. `log_gap_positive` assumes
positive time spacing and a ratio strictly between zero and one. A finite-model
bound does not establish a continuum or infinite-volume Yang–Mills mass gap; the
saved report explicitly sets `continuumMassGapProved` to `false`.

## 2. Hypotheses and custom axioms

A theorem with parameters such as `hGap : GapAt spectrum delta` proves an
implication. Applying it to a physical or geometric model still requires proving
that model satisfies the hypothesis. This differs from introducing a custom
axiom without proving it.

The repository deliberately includes both kinds of conditional material:

- M0's [`Conditional.lean`](../research-ide/mathscope-m0/lean/MathScope/M0/Conditional.lean)
  introduces `MathScope.M0.Conditional.selectedSpectrum` and
  `MathScope.M0.Conditional.userAssumedGapAtOne`. Its reported consequence depends
  on those named custom axioms. The independent finite, analytic, and comparison
  modules do not import that module.
- P8's [`ConditionalTarget.lean`](../research-ide/mathscope-m3/p8/lean/conditional/ConditionalTarget.lean)
  deliberately assumes the literal target `2 + 2 = 4` as
  `MathScope.P8.Conditional.assumedTarget`. The dependent theorem exercises the
  assumption ledger and removal control. Its grade remains
  `CONDITIONAL_ON_TARGET`, and its saved report sets `independentTargetProved`
  to `false`. The elementary truth of that statement does not turn this
  particular axiom-dependent declaration into an independent proof.
- M0's [`Open.lean`](../research-ide/mathscope-m0/lean/MathScope/M0/Open.lean)
  contains research metadata. Compiling names for open RH, BSD, or continuum
  Yang–Mills problems does not prove them.

The auditors distinguish the standard foundational axioms `propext`,
`Classical.choice`, and `Quot.sound` from custom assumptions. Exact axiom sets
vary by target and are recorded with the full type. Inspect those sets rather
than applying a blanket “axiom-free” or “all claims proved” label to the repository.

## 3. Pinned environments

Use each package's recorded environment. The component environment and the
original upstream Navier–Stokes environment are different.

| Environment | Lean toolchain and kernel commit | Dependencies |
| --- | --- | --- |
| Golden algebra | `leanprover/lean4:v4.34.0-rc2`; `6a10ac8c22beadecabdbb0919c2b50214762f91d` | Lean core only; no external packages. [`replay.py`](../formal/replay.py) also pins the complete source and claim manifest hashes. |
| Recorded MathScope component environment; P8 and real spectral Lake packages | `leanprover/lean4:v4.34.1`; `5045d0056413266e57c625dcd7c365b10e377c52` | Mathlib commit `d13f23b723b8a846827a245b89c10fc7d3f11612`. See [P8 pins](../research-ide/mathscope-m3/p8/lean/pins.json) and [real spectral pins](../research-ide/mathscope-m3/gauge/lean/real-pins.json). Individual core-only component files need not import mathlib. |
| Original upstream Navier–Stokes build and Comparator | `leanprover/lean4:v4.34.0-rc2` | Upstream commit `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`, mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0`, and the separately pinned Comparator/exporter/kernel tools in [`pins.json`](../tools/ns-original-ci/pins.json). |

## 4. Independent reproduction

Use a disposable clone or worktree of the recorded revision. Install the official
Lean toolchains listed above and make the `lean`/`lake` launchers available before
running the compiler steps. Python 3 and, for P8's deterministic input exporter,
Node.js are required. Dependency retrieval requires network access. The wider
[installation guide](../research-ide/docs/INSTALL_AND_REPRODUCIBILITY_EN.md)
describes the research runtime separately.

The following blocks start from the repository root. Output goes into a fresh
temporary directory, so archived evidence is preserved. Dependency preparation
and Lean compilation also create local Lake/build artifacts in the disposable
checkout. Retain the generated output directory if you want to cite your run.

### Golden algebra

```sh
mathscope_golden_output="$(mktemp -d)"
python3 -B formal/replay.py --output "$mathscope_golden_output/golden-replay.json"
```

The replay checks the source, full claim manifest, toolchain, actual Lean version,
and kernel commit before checking all three expected axiom reports. It returns
nonzero for a failed verification; a missing runtime is an error. A successful
local receipt records `state.run = SUCCESS`, the exact source and scope, and the
new execution's output. A saved local receipt is not an authenticated cloud
attestation and cannot establish freshness after being imported elsewhere.

### P8 finite consumers and the separate conditional exercise

Static validation can run without Lean:

```sh
python3 -B research-ide/mathscope-m3/p8/tools/audit_lean.py --check-static
```

For fresh compilation with the pinned toolchain:

```sh
set -e
mathscope_p8_output="$(mktemp -d)"
(
  cd research-ide/mathscope-m3/p8/lean
  lake update
  lake exe cache get
)
python3 -B research-ide/mathscope-m3/p8/tools/audit_lean.py \
  --output "$mathscope_p8_output/finite"
python3 -B research-ide/mathscope-m3/p8/tools/audit_conditional_lean.py \
  --output "$mathscope_p8_output/conditional"
```

The finite auditor requires all 12 named targets, exact printed types and axiom
sets, deterministic generated input/source, and a recorded recursive import
closure. It also requires eight false propositions to fail with the expected
semantic diagnostics. A missing import or a crashed compiler does not count as
that negative control. Successful output is `finite/audit.json` with status
`KERNEL_CHECKED_FINITE_SCOPES`.

The second auditor checks the intentionally conditional declaration and requires
rejection after removing the custom assumption. Its successful outcome is
`CONDITIONAL_SOURCE_CHECKED_AND_REMOVAL_REJECTED`, still graded
`CONDITIONAL_ON_TARGET`.

### Real finite spectral bridge

```sh
python3 -B research-ide/mathscope-m3/gauge/verify_real_lean.py --check-static
```

For fresh compilation:

```sh
set -e
mathscope_spectral_output="$(mktemp -d)"
(
  cd research-ide/mathscope-m3/gauge/lean
  lake update
  lake exe cache get
)
python3 -B research-ide/mathscope-m3/gauge/verify_real_lean.py \
  --output "$mathscope_spectral_output/real-spectral"
```

Successful `audit.json` has status `KERNEL_CHECKED_REAL_FINITE_SCOPES`, the eight
audited types and axiom sets, environment/import hashes, and positive and
assumption-removal consumer logs. A source/pin check alone prints that Lean has
not run and cannot substitute for this result.

### Earlier M0/M1 component audits

The [M0 notes](../research-ide/mathscope-m0/docs/lean-notes.md) document its module
layout, pinned Lake build, and two rejection controls. M1's arithmetic, gauge,
and Navier `lean/reproduce.py` files preserve the historical audit procedure.
Those legacy scripts expect the original `research-ide/lean-4.34.1-linux`,
`research-ide/mathlib-ym-check`, and `/tmp/mathscope-lean-embed` layout; some write
reports directly over their archived evidence paths. M1 arithmetic and Navier
source folders are not standalone Lake projects in this checkout.

Consequently, these legacy scripts are not advertised as clean-clone, one-command
reproduction. Reconstruct their documented environment in a disposable workspace
before running them and save new evidence separately. The portable P8 package
recompiles explicitly pinned inherited M1 arithmetic files, but its selected
consumer scope does not cover every M1 theorem.

### Original upstream Navier–Stokes verification

Use the [Pinned original NS verification workflow](../.github/workflows/ns-original-verification.yml)
and [runner instructions](../tools/ns-original-ci/README.md) for the full original
default build and the independently protected Comparator. They are separate
gates with separate fresh source checkouts. The protected run requires the
specified Linux user/session setup, negative sandbox probes, unchanged upstream
configuration, and the mandatory external kernel. A timeout, failed preflight,
or merely running job leaves the corresponding gate unverified.

The selected upstream files under
[`sources/official-repo`](../research-ide/mathscope-m1/navier/sources/official-repo)
are copied upstream material with a retained [upstream license](../research-ide/mathscope-m1/navier/sources/official-repo/LICENSE).
MathScope's [`SourceAdapter.lean`](../research-ide/mathscope-m1/navier/lean/MathScope/Navier/SourceAdapter.lean)
is a distinct project consumer. Copied source, project integration, and a
contribution accepted by the upstream repository are different provenance claims;
this inventory establishes only the first two where their files are present.

## 5. Archived CI evidence and the browser boundary

The checked-in P8 receipts identify [Actions run 38213076249](https://github.com/leegahuyn/MathScopeCompute/actions/runs/38213076249)
at commit `4410aa76760a0665f709e82f3422604a66c4056f`. The real spectral receipt
identifies [Actions run 38215697672](https://github.com/leegahuyn/MathScopeCompute/actions/runs/38215697672)
and records its source/workflow commits separately. Both reports are dated
2026-10-12 UTC. These links identify recorded runs; this documentation audit did
not re-poll their live status or download retained Actions artifacts.

The [P8 workflow](../.github/workflows/p8-verification.yml) separates exact
computational/static checks from the pinned kernel audit. The
[real spectral workflow](../.github/workflows/gauge-real-spectral-verification.yml)
executes its own pinned auditor. CI definitions, badges, and uploaded JSON are
useful evidence locators; the actual run, source revision, full types, axioms,
logs, and return codes determine what was checked.

M0's browser status `LOCAL_AUDIT_VERIFIED` means the browser checked exact shipped
source and audit identity against its release allowlist. It does not start a new
Lean compiler. Its in-memory receipt branding is not a cryptographic signature.
P8 and real spectral imported reports explicitly retain
`UNTRUSTED_REQUIRES_REEXECUTION`. Keep those distinctions when displaying results,
citing evidence, or assessing modified source.

## 6. Checks performed for this documentation audit

The source review used Python **3.12.16** and Node.js **24.22.3**. No Lean
executable was on `PATH`.

| Check | Observed outcome | What it establishes |
| --- | --- | --- |
| `formal/replay.py`'s `check_package()` | Passed | Golden source, full manifest, and toolchain text match the replay's pinned values. No compiler was invoked. |
| P8 `audit_lean.py --check-static` | Passed | Shipped source/pin checks pass. Its own output states that Lean has not been executed. |
| Real spectral `verify_real_lean.py --check-static` | Passed | Shipped source/pin checks pass. Its own output states that Lean has not run. |
| `node --test research-ide/mathscope-m0/tests/proof.test.mjs` | 24 passed, 0 failed, 0 skipped | JavaScript source/audit binding, tampering rejection, receipt behavior, and conditional grading. These tests do not compile Lean. |

Further work includes fresh compiler execution in the pinned environments,
portable setup for the legacy component audit drivers, and the mathematical
bridges explicitly excluded by each declaration. Project completion checklists
and research milestones are not substitutes for those proofs.
