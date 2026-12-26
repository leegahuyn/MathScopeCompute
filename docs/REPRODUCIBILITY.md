# Reproduce a MathScopeCompute result

MathScopeCompute has several independent execution paths. Choose the path
that matches the claim you want to inspect; a successful run on one path does
not validate all of the other research modules.

| Path | Entry point | Result and scope |
| --- | --- | --- |
| Small Python examples | `python -m examples.ode_decay` and the two related examples | Fresh floating-point comparisons with known ODE, PDE and finite-matrix references. |
| Standalone research CLI | `research-ide/tools/mathscope-en.mjs` | A bounded research-worker computation with exported inputs, results, environment and file hashes. |
| Python HTTP service | `uvicorn app.main:app` | The selected adapter's result and its explicit evidence grade; native P7 features require the full dependency set. |
| Lean replay | `formal/replay.py` or the documented research Lean workflow | A fresh check of particular pinned theorem sources and assumptions, when the required toolchain is available. |

## 1. Record the source version

Clone the repository and keep the commit identifier with your results:

```bash
git clone https://github.com/leegahuyn/MathScopeCompute.git
cd MathScopeCompute
git rev-parse HEAD
git status --short
```

For a result from a particular release or paper, check out its cited commit
before installing dependencies. Retain any local changes alongside the
receipt. A commit identifier describes committed files; it does not account
for uncommitted edits. Do not alter archived source bindings or historical
evidence to make a new execution appear identical to an old one.

## 2. Run the small Python examples

Python 3.12 is the tested version for these examples. From the repository root:

```bash
python3.12 -m venv .venv-examples
source .venv-examples/bin/activate
python -m pip install -r examples/requirements.txt
mkdir example-runs
python -m examples.ode_decay --output example-runs/ode-decay.json
python -m examples.poisson_convergence --output example-runs/poisson.json
python -m examples.laplacian_spectrum --output example-runs/spectrum.json
```

On Windows PowerShell, activate with
`.venv-examples\Scripts\Activate.ps1`. Use a Python executable appropriate to
your installation. Choose new output paths on each run; the examples refuse
to overwrite existing receipt files.

All three commands should return exit code 0 and `status: "PASS"`. Read the
individual `checks`, not just the status. The JSON records each input,
measured comparison, selected source hashes and direct dependency versions.
The [example guide](../examples/README.md) describes the independent
references, actual recorded results and limits of each check.

This environment pins the six direct example dependencies. Transitive
dependencies, operating-system libraries and CPU behavior are not fully
locked. The examples run offline after installation and do not require the
native PARI runtime, HTTP service or a Lean toolchain.

To run the existing tests for these three adapters in the same environment:

```bash
python -m pip install 'pytest>=8.3,<9'
python -m pytest -q tests/test_ode.py tests/test_poisson.py tests/test_spectrum.py
```

## 3. Run a bounded research CLI calculation

The existing CLI requires Node.js 24 or later. Its bundled worker does not
require `npm install` for this example. From the repository root:

```bash
cd research-ide
node --version
node tools/mathscope-en.mjs list
node tools/mathscope-en.mjs run prime-1000 --out ./runs/prime-1000-fresh
```

Use a new output directory. This preset enumerates the primes in `[2, 1000]`;
the expected interval count is `168`. Inspect `result.json` and `summary.json`
for status and input coverage. The output directory also includes
`request.json`, `environment.json`, `replay-bundle.json` and
`files-manifest.json`. Finite enumeration does not settle a statement about
all primes, and the CLI run is not a Lean kernel execution.

The CLI returns 0 for completed, 2 for partial, 3 for a precision/budget
boundary, 4 for unsupported, 130 for cancellation, and 1 for other errors.
Some research presets deliberately return partial results. Preserve that
status and its stated remaining obligations.

For the other existing presets and detailed replay behavior, use the
[English installation and reproduction guide](../research-ide/docs/INSTALL_AND_REPRODUCIBILITY_EN.md).
For larger M3 jobs, follow the dedicated
[execution workspace guide](../research-ide/mathscope-m3/CI_EXECUTION_WORKSPACES.md).
Check a verifier's output paths before running it: some existing research
tools update their evidence directories. Use a disposable checkout if a
verifier writes historical locations.

## 4. Use the HTTP service or Lean replay

For the full HTTP service, use **Linux, Python 3.12, GCC, and make**, with network
access during dependency installation. The mandatory PARI/GP package builds from
source and rejects non-Linux systems. See its
[build instructions](../research-ide/mathscope-m3/p7/pari_runtime/README.md), the
[root quickstart](../README.md), and [service reference](COMPUTE_SERVICE.md).
The full `requirements.txt` includes
additional API and native research dependencies; it is a different setup from
`examples/requirements.txt`. Record the adapter identifier, complete
`inputSpec`, environment and complete returned result if you intend to replay
an HTTP computation. Numerical replay and formal proof replay are distinct
operations.

To use the same PARI source cache as CI on Linux, run these commands from
the repository root with curl and pip caching enabled.

```bash
archive=$(python tools/prepare_pari.py) &&
  MATHSCOPE_PARI_SOURCE_ARCHIVE="$archive" python -m pip install -r requirements.txt
python -m pytest -q
```

The helper checks the size and SHA-256 from the preserved P7 recipe on every
use. If there is no valid cached file, it tries the official server and then
[Debian Snapshot](https://snapshot.debian.org/package/pari/2.19.0-1/) over
HTTPS, with two rounds at most. Only a verified archive enters the pip cache.
The package checks it again and compiles GP locally. Its provenance records
the local source cache, while the preparation log records the download origin.

For Lean, start with the
[formal verification inventory and scope](FORMAL_VERIFICATION.md) and
[Golden source replay instructions](../formal/README.md). The Golden replay
command, from the repository root with its exact pinned toolchain installed,
is:

```bash
python formal/replay.py --output golden-local-receipt.json
```

Choose a fresh output filename. The replay checks pinned source/manifest
hashes, the Lean runtime and theorem axioms. The Golden package contains
three algebraic identities; successful compilation does not prove PDE
existence, uniqueness, analytic regularity or an infinite spectral claim.
Other research Lean sources use their separately documented pins. Do not
replace a missing or failed toolchain run with a saved passing receipt.

## 5. Interpret and preserve evidence

The preserved research distribution's integrity check is
`python3 tools/verify_english_release.py`, run from `research-ide/` in a clean
checkout. Run it before building the full PARI package, or use a separate clean
checkout: that build can leave ignored `pari_runtime/build/` and
`pari_runtime/src/mathscope_p7_pari.egg-info/` files that the historical verifier
counts as extra distribution members. This is distinct from a change to a
tracked source or evidence file. Do not regenerate a release manifest to absorb
local build artifacts.

Keep fresh outputs separate from the repository's archived evidence. Store
the exact request, source commit and local diff, dependency versions, runtime
version, status, tolerances, limitations and any failed checks together. A
checksum can detect a changed file; it cannot establish authorship or turn a
numerical estimate into a theorem.

The new example receipts in
[`examples/reference-results`](../examples/reference-results) record actual
runs on 2026-12-05 UTC (2026-12-06 in Korea). They passed all comparisons, and
the existing targeted adapter tests reported **4 passed** under Python
3.12.16 and pytest 8.4.2. The documented example requirements were also installed
in a separate clean virtual environment; all three examples passed there
without the full service dependencies. The independent CLI `prime-1000` run
completed under Node.js 24.22.3 and returned 168 primes. These checks cover only the named
examples and tests; they are not a claim that the entire research archive,
all M3 criteria or every Lean project was rerun.

The numerical receipts were generated while the example additions were
uncommitted, on base commit
`50e3a6262faf0b4844356ce06af6fb28d83afcf8`. Their selected working-tree source
digests identify the code actually executed. New runs after committing these
files will legitimately have a different `gitCommit` and timestamp.
