# MathScopeCompute

Open research software for reproducible numerical experiments, computational
topology, and source-linked mathematical verification.

MathScopeCompute combines a Python computation service with a standalone
JavaScript research workspace and scoped Lean components. It helps researchers
run bounded examples, inspect assumptions, export evidence, and distinguish
computed results from statements checked by a proof assistant.

**Start here:** [researcher examples](examples/README.md) ·
[installation and reproduction](docs/REPRODUCIBILITY.md) ·
[Lean source and verification](docs/FORMAL_VERIFICATION.md) ·
[license and provenance](docs/LICENSING.md)

## MathScope v0.3.1 web workspace

The public GitHub Pages website is live, with an English default and a Korean
language option. Both languages use the name **MathScope v0.3.1**:

| Surface | Address |
| --- | --- |
| English default | [MathScope v0.3.1](https://leegahuyn.github.io/MathScopeCompute/) |
| Korean option | [MathScope v0.3.1 — 한국어](https://leegahuyn.github.io/MathScopeCompute/ko/) |
| Source and deployment status | [Current cutover status](docs/GITHUB_PAGES_CUTOVER_2026-12-06.md) · [Initial migration record](docs/GITHUB_PAGES_MIGRATION_2026-12-06.md) |

The repository now contains the complete public WebsitePublisher snapshot:
**five pages and 51 assets**, including the older stable workspace, English
archive, Desktop Source Kit, and M3 Picard audit. The reproducible Pages build
uses those tracked files without fetching WebsitePublisher. Original research
payloads and historical proof statuses are preserved and checked by SHA-256.

The core browser workspace defaults to CPU visualization. On entry it asks
whether to use AI: **No** opens manual use; **Yes** opens provider selection and
then the separate optional AI workspace. No API key is required for manual
browser use. Advanced Python computations and Lean verification still use
their separate execution services; GitHub Pages hosts the static interface.

The live Render settings now accept the Pages origin for Python and Lean;
**22 focused HTTP/WebSocket checks passed**. Browser C014 Final Verify returned
the supported formal result for its existing pinned build. Interactive cloud
Lean LSP remains **experimental / infrastructure HOLD** after a real session
exceeded the service's 512 MB memory limit. The service recovered; no paid
upgrade was made.

Google Search Console ownership is verified and English/Korean indexing
requests were accepted. Google successfully fetched the eight-URL sitemap in
a live test, but its sitemap report still showed **Couldn't fetch / 0
discovered pages** at the recorded check. Processing and indexing remain
unconfirmed. The [cutover record](docs/GITHUB_PAGES_CUTOVER_2026-12-06.md)
documents the checks, evidence, and remaining limits.

See the [deployment guide](docs/GITHUB_PAGES_DEPLOYMENT.md) for Pages settings,
backend origins, local reproduction, and search configuration.

## What you can do

| Area | Available functionality | Entry point |
| --- | --- | --- |
| Numerical analysis | ODE integration, a finite-difference Poisson solver, finite Laplacian spectra, matrix resolvents, and bounded optimization/reference models | [Three executable examples](examples/README.md), [`app/adapters`](app/adapters) |
| Computational topology | GUDHI and Ripser adapters with explicit filtration, coefficient field, intervals, and approximation metadata | [Topology contract](docs/COMPUTE_SERVICE.md#b7-topology-contract) |
| Elliptic and structural experiments | A periodic-torus fixture, finite Fourier calculations, structural index examples, and numerical replay records | [Golden fixture and replay](docs/COMPUTE_SERVICE.md#stage-8-connected-golden-fixture-and-executable-replay) |
| Research workspace | Local Worker/CLI execution, typed records, source-bound exports, and English guides to the M0/M1 and M3 workspaces | [`research-ide`](research-ide/README.md) |
| Public v0.3.1 UI | English default, Korean language option, CPU visualization, and optional user-selected cloud AI | [Public presentation source](web/public-release/README.md) |
| Formal verification | Lean declarations, pinned environments, explicit hypotheses and axiom reports, and separate archived/fresh-run evidence | [Formal verification guide](docs/FORMAL_VERIFICATION.md) |

The Python service exposes 16 adapters. Some are deliberately bounded reference
models; the [API reference](docs/COMPUTE_SERVICE.md#api) describes their scope.
Planned integrations are not implemented features.

### Evidence has a scope

Numerical output is evidence about the specified computation. A finite matrix,
sampled complex, or finite spectral bound does not by itself establish a theorem
about an infinite operator, an unsampled space, or a continuum physical theory.
The Python service's own evidence grade is `NUMERICAL INDICATOR`.

Lean results apply to the exact declarations, hypotheses, and axioms reported for
each target. A source checksum, an archived compiler report, and a new successful
Lean run are distinct checks. The repository includes conditional examples and
open obligations; see the [formal scope](docs/FORMAL_VERIFICATION.md) and
[current research status](research-ide/docs/CURRENT_STATUS_EN.md).

## Quickstart: run a small numerical experiment

The documented Python environment is **Python 3.12**. From a fresh clone:

```sh
git clone https://github.com/leegahuyn/MathScopeCompute.git
cd MathScopeCompute
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r examples/requirements.txt
python -m examples.ode_decay
python -m examples.poisson_convergence
python -m examples.laplacian_spectrum
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell instead.
These scripts use the project's actual adapters, compare them with analytic
reference values, print JSON results, and exit nonzero when a check fails. They
run locally without a hosted account, API key, or HTTP service after the Python
dependencies have been installed.

- **ODE decay:** compare `y' = -y/2`, `y(0) = 2` with `2 exp(-t/2)`.
- **Poisson convergence:** check a manufactured solution on finer grids and
  measure the observed order of convergence.
- **Laplacian spectrum:** compare the finite-difference matrix's eigenvalues with
  the exact eigenvalue formula for that finite matrix.

See [examples/README.md](examples/README.md) for parameters, output files,
reference receipts, tolerances, and limits. The example requirements are a
smaller environment than the complete web service.

## Run the complete Python service

The complete service installation requires **Linux, Python 3.12, GCC, and make**
for its mandatory source-built PARI/GP package. Dependency installation also
requires network access. From the repository root, in a Python 3.12 environment:

```sh
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Open [the local API documentation](http://127.0.0.1:8000/docs) or query
`GET /health` and `GET /v1/capabilities`. Read the
[installation guide](docs/REPRODUCIBILITY.md) and [PARI runtime build notes](research-ide/mathscope-m3/p7/pari_runtime/README.md)
before installing the full stack on a new system. The small examples above do
not require this native PARI build.

The job API uses per-job credentials and in-memory state. Run one web worker per
service instance; job routing and persistence across multiple workers are not
implemented. Configuration, API examples, replay semantics, and the existing
deployment contract are in [COMPUTE_SERVICE.md](docs/COMPUTE_SERVICE.md).

## Run the standalone research CLI

The research CLI uses **Node.js 24 or later** and has a separate entry point from
the Python service:

```sh
cd research-ide
node tools/mathscope-en.mjs list
node tools/mathscope-en.mjs run prime-1000 --out ./runs/prime-1000
```

Use a fresh output directory for each run. The `prime-1000` example returns 168
primes up to 1,000. The English M0/M1 edition documents **70 original acceptance
criteria** and **59 runnable examples**; these describe the edition, not a claim
that every mathematical objective is proved.

- [English research installation and reproduction](research-ide/docs/INSTALL_AND_REPRODUCIBILITY_EN.md)
- [Original acceptance criteria](research-ide/docs/ACCEPTANCE_CRITERIA_EN.md)
- [M3 criterion review and remaining obligations](research-ide/mathscope-m3/M3_ALL64_REVIEW_KO.md)
- [M3 recorded source executions and CI workspaces](research-ide/mathscope-m3/CI_EXECUTION_WORKSPACES.md)

The current main-branch M3 assessment preserves **56 of 64 accepted criteria**
and eight remaining original requirements. Later experiments or a passing
finite example must not be substituted for that recorded assessment.

## Reproduce and verify

The [reproduction guide](docs/REPRODUCIBILITY.md) separates small offline examples,
the full Python service, the Node research workspace, and optional Lean
compilation, with prerequisites and expected outputs.

For the full Python service test suite:

```sh
python -m pytest -q
```

For the preserved English research distribution's integrity check:

```sh
cd research-ide
python3 tools/verify_english_release.py
```

Run this check in a clean research tree, before the full PARI package build.
That build can leave ignored `build/` and `.egg-info/` files inside the package;
the historical release verifier includes those extra files in its membership
check. A separate clean checkout avoids this local build-artifact mismatch.

Integrity checks establish consistency with committed manifests; they do not
re-prove mathematical claims. See [this documentation release's verification
record](docs/VERIFICATION_2026-12-06.md) for exactly what was run, and
[FORMAL_VERIFICATION.md](docs/FORMAL_VERIFICATION.md) for fresh Lean commands,
historical CI receipts, and portability limits of older audit drivers.

## Repository map

| Path | Contents |
| --- | --- |
| [`app/`](app) | FastAPI service, adapters, evidence records, and job/replay APIs |
| [`tests/`](tests) | Python service and adapter tests |
| [`examples/`](examples) | Small researcher examples and recorded reference results |
| [`formal/`](formal) | Golden algebra source, fixed claim manifest, and pinned replay script |
| [`web/site-source/`](web/site-source) | Complete, immutable public website export and SHA-256 inventory |
| [`tools/build_github_pages.py`](tools/build_github_pages.py) | Reproducible full-site GitHub Pages build |
| [`research-ide/`](research-ide) | Research Worker, CLI, M0/M1/M3 source, documentation, and archived evidence |
| [`web/public-release/`](web/public-release) | Public CPU workspace, English/Korean UI, optional AI handoff, and JavaScript checks |
| [`tools/ns-original-ci/`](tools/ns-original-ci) | Separate pinned upstream Navier–Stokes build/Comparator workflow |
| [`docs/`](docs) | Installation, service, licensing, and verification guides |

## Published workspaces

- [MathScope v0.3.1 — English (default)](https://leegahuyn.github.io/MathScopeCompute/)
- [MathScope v0.3.1 — Korean](https://leegahuyn.github.io/MathScopeCompute/ko/)
- [Previous WebsitePublisher site — export earlier local sessions here](https://project29770.websitepublisher.ai/?lang=en)
- [Current deployment, service, and search status](docs/GITHUB_PAGES_CUTOVER_2026-12-06.md)
- [Initial GitHub Pages migration and verification](docs/GITHUB_PAGES_MIGRATION_2026-12-06.md)
- [Earlier public-release verification record](docs/PUBLIC_RELEASE_2026-12-06.md)
- [Optional cloud AI: connection and privacy contract](docs/OPTIONAL_AI_GATEWAY.md)
- [Archived English research release](https://github.com/leegahuyn/MathScopeCompute/releases/tag/mathscope-research-en-2026.10.10.2)

The opening screen asks whether to use AI. Choose **No** to use the CPU workspace
manually, or **Yes** to select a provider and open the separate AI workspace.
No model request is sent automatically. Cloud AI uses the caller's own API key
and provider billing; no owner-funded key is shared. Basic browser work does
not require a GPU or an AI account. Advanced Python computations and Lean
verification still use separate services when requested.

Hosted pages and archived releases may reflect different revisions. For a
research citation or reproducible comparison, record the exact Git commit,
input, environment, and evidence receipt you used. Link to upstream sources
separately when relying on their results.

## Contributing

Bug reports, reproducibility reports, documentation improvements, and scoped
adapter or proof contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md)
for the project structure, useful checks, and the evidence needed for a claim.
Preserve historical evidence and third-party notices when making changes.

## License

Except for the separately licensed and archival materials described in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), the original MathScopeCompute
software and accompanying project documentation are licensed under the
[MIT License](LICENSE). This grant covers rights held by the MathScopeCompute
contributors and takes effect with this licensing update.

Copied OpenAI, Lean, mathlib, and Comparator source retains its Apache-2.0
notices. The existing PARI runtime package retains its GPL-2.0-or-later license.
Dependencies, historical archives, compiled proof artifacts, and media are not
blanket-relicensed by the root MIT file. See [licensing scope and provenance
review](docs/LICENSING.md) for the boundaries.
