# Offline examples for researchers

These three small programs call the existing Python adapters directly. Each
uses a known reference problem, checks its result independently, and emits a
JSON receipt with inputs, tolerances, dependency versions and selected source
hashes. They run locally without the HTTP service, a browser, credentials or
network calls after dependency installation.

| Example | Question | Independent comparison |
| --- | --- | --- |
| [`ode_decay.py`](ode_decay.py) | Does the ODE solver reproduce exponential decay? | Compare 81 samples on `[0, 4]` with `2 exp(-t/2)`; maximum sample error must be below `1e-8`. |
| [`poisson_convergence.py`](poisson_convergence.py) | How does the finite-difference error change as the grid is refined? | Compare the computed sine solution with both the analytic function and the closed-form discrete solution on 7, 15 and 31 interior points per coordinate. |
| [`laplacian_spectrum.py`](laplacian_spectrum.py) | Do six computed eigenvalues agree with the finite-grid reference? | Compare the spectrum of the 225-by-225 matrix with the discrete sine formula; maximum eigenvalue error and eigenpair residual must be below `1e-8`. |

## Install

Use Python 3.12; the reference runs used Python 3.12.16. From the repository
root, create an isolated environment:

```bash
python3.12 -m venv .venv-examples
source .venv-examples/bin/activate
python -m pip install -r examples/requirements.txt
```

On Windows PowerShell, activate with
`.venv-examples\Scripts\Activate.ps1` instead. If your Python 3.12 executable is
named `python` or `python3`, use that name in the first command.

[`requirements.txt`](requirements.txt) pins the six direct dependencies used
for these runs. It is an example environment, not a complete lock of transitive
dependencies or an installation of every service feature. GUDHI and Ripser are
included because `app.adapters` currently imports its registry eagerly, even
when the selected example uses only SciPy. The native P7 PARI runtime is not
needed for these examples. See the [project quickstart](../README.md) for the
full service installation.

## Run

Run all commands from the repository root:

```bash
python -m examples.ode_decay
python -m examples.poisson_convergence
python -m examples.laplacian_spectrum
```

The JSON field `status: "PASS"` means every check listed in that example passed.
The process returns exit code 0 on success and 1 on a failed comparison. Import,
runtime or filesystem errors also cause a nonzero exit. Each result preserves
the adapter's `NUMERICAL INDICATOR` evidence grade.

To preserve a fresh receipt, choose a new filename:

```bash
mkdir example-runs
python -m examples.ode_decay --output example-runs/ode-decay.json
python -m examples.poisson_convergence --output example-runs/poisson.json
python -m examples.laplacian_spectrum --output example-runs/spectrum.json
```

Use another directory or filenames for subsequent runs. `--output` creates
files exclusively: an existing file is rejected rather than replaced. Create
the parent directory first. Output is also printed to the terminal.

## Recorded results

The checked-in receipts below were generated on 2026-12-05 UTC
(2026-12-06 in Korea), with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
Pydantic 2.13.4, mpmath 1.3.0, GUDHI 3.13.0 and Ripser 0.6.15 on Linux x86-64.
All three examples passed their listed checks.

| Receipt | Observed result |
| --- | --- |
| [ODE decay](reference-results/ode_decay.json) | Maximum sampled error `3.985e-11`; computed `y(4) = 0.2706705664846817`. |
| [Poisson convergence](reference-results/poisson_convergence.json) | Maximum grid errors `0.01295075`, `0.00321896`, `0.000803578`; observed orders `2.00837` and `2.00209`. |
| [Finite Laplacian spectrum](reference-results/laplacian_spectrum.json) | Maximum discrete eigenvalue error `4.974e-13`; maximum eigenpair residual `8.745e-13`. |

The receipts record the checkout's base commit
`50e3a6262faf0b4844356ce06af6fb28d83afcf8`: the examples were new working-tree
files when these runs were made. That commit alone does **not** contain the
example additions. `selectedSourceSha256` records the actual bytes of the
listed example, adapter and shared helper files. Those hashes are a limited
source binding, not a complete repository attestation.

Timestamps, platform descriptions and floating-point rounding can differ in a
fresh run. Compare the inputs, checks, tolerance values and selected source
hashes; do not expect identical JSON files or use a checksum alone as evidence
of mathematical correctness.

## What these examples establish

The ODE comparison checks sampled values, not every point in a continuous
trajectory. The Poisson example measures convergence on three grids; it does
not prove convergence for arbitrary grids or right-hand sides. The spectrum
example concerns a finite matrix, not the full spectrum of an infinite
operator. Its first finite eigenvalue is compared with `2 pi^2` only to show
the discretization difference.

The comparisons use ordinary floating-point arithmetic. They provide neither
rigorous interval enclosures nor Lean proofs. See
[formal verification scope](../docs/FORMAL_VERIFICATION.md) for the separate
Lean sources and replay requirements.

## Adapt an example

Start with the `spec` dictionary in the selected program. The ODE example can
be adjusted within the `linear_scalar` model by changing `a`, `y0` or the time
interval; update its reference expression and sign/monotonicity checks at the
same time. The Poisson adapter implements the fixed manufactured sine
problem: `gridN` changes its resolution, not its forcing function or domain.
The spectrum adapter exposes `gridN` and `k`; keep `k` below the matrix
dimension and review tolerances when scaling the problem.

Preserve the original receipt and write a new one for changed inputs. If a
comparison fails, inspect its assumptions and measured errors before changing
the threshold. For additional entry points and the existing Node research
CLI, see the [reproduction guide](../docs/REPRODUCIBILITY.md).
