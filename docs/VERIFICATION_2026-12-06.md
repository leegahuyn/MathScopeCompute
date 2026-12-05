# Open-source documentation update: verification record

Reviewed on **2026-12-06 (Asia/Seoul)**. The source baseline was
`50e3a6262faf0b4844356ce06af6fb28d83afcf8`; this update adds licensing, navigation,
reproduction/formal-scope documentation, and three small researcher examples.
The original application, tests, workflows, research sources, acceptance
criteria, archived evidence, and pinned manifests were not changed.

## Results

| Check | Observed result | Scope |
| --- | --- | --- |
| Fresh Python 3.12 virtual environment; `python -m pip install -r requirements.txt` | PASS, including a new build of the pinned PARI/GP package | Complete service installation on this Linux environment |
| `python -m pytest -q` in that environment | **161 passed**, one upstream deprecation warning, 27.09 seconds | Existing Python service and adapter tests |
| FastAPI TestClient `GET /health` and `GET /v1/capabilities` | Both HTTP 200; health reports MathScopeCompute 0.3.1 | In-process API smoke check, not a live deployment check |
| All three examples in an isolated environment installed solely from `examples/requirements.txt` | PASS: 6 ODE, 6 Poisson, and 7 spectrum checks | Small floating-point comparisons against analytic/discrete references |
| Existing `test_ode.py`, `test_poisson.py`, `test_spectrum.py` | **4 passed** | Focused adapter regression checks in the example environment with pytest added |
| `node tools/mathscope-en.mjs run prime-1000 --out <fresh-directory>` | COMPLETED, **168 primes** | Bounded standalone research CLI execution |
| `python3 tools/verify_english_release.py` in a clean research tree | `SOURCE_AND_ENGLISH_BINDINGS_VERIFIED` | Preserved source, translation, archive, and manifest consistency |
| Golden source/manifest/toolchain hashes | PASS | Static package integrity; no Lean process |
| P8 and M3 real spectral `audit_lean.py --check-static` | PASS | Static consistency of the respective pinned packages |
| M0 proof-provenance JavaScript tests | **24 passed**, zero failures/skips | Provenance handling and grading behavior; no Lean process |
| New example receipt source digests and output-file protection | PASS | Selected executed source bytes match; existing receipt files are refused without modification |

The full pytest warning came from `fastapi.testclient`: Starlette deprecates its
`httpx` TestClient integration in favor of `httpx2`. It did not fail a test. This
documentation update does not change that existing dependency configuration.

## Environments

The full service installation used Linux x86-64 with glibc 2.41 and Python
**3.12.16**. Selected installed versions were:

| Package | Version |
| --- | --- |
| FastAPI / Starlette | 0.165.2 / 1.10.0 |
| NumPy / SciPy | 2.5.5 / 1.18.1 |
| Pydantic | 2.14.4 |
| pytest / httpx | 8.4.2 / 0.29.0 |
| GUDHI / Ripser | 3.13.0 / 0.6.15 |
| mpmath / python-flint | 1.4.1 / 0.9.0 |
| mathscope-p7-pari | 2.19.0.1 |

The example environment deliberately uses the versions pinned in
[`examples/requirements.txt`](../examples/requirements.txt), which differ from
some versions resolved by the full service's ranges. Its actual numerical
receipts and environment are recorded in
[`examples/reference-results`](../examples/reference-results), with interpretation
in the [example guide](../examples/README.md). Both Python environments were
tested separately. Neither dependency set is a complete cross-platform lock.

The CLI and JavaScript checks used **Node.js 24.22.3**. No Lean executable was
available in the audit environment. **No fresh Lean kernel compilation is
claimed.** The [formal verification guide](FORMAL_VERIFICATION.md) distinguishes
archived compiler/CI evidence, today's static checks, and commands for a new
compiler run with the correct pinned toolchain.

## Preserved research distribution

The successful unmodified integrity verifier reported:

```json
{
  "status": "SOURCE_AND_ENGLISH_BINDINGS_VERIFIED",
  "originalFilesVerified": 693,
  "sourcePinsMatched": 50,
  "translatedCriteria": 70,
  "englishExampleLabels": 59,
  "editionArtifactsVerified": 8269,
  "postV54AddonArtifactsVerified": 1528,
  "auxiliaryOriginalImagesVerified": 242,
  "baselineCounts": {"PASS": 61, "PARTIAL": 7, "BLOCKED": 2},
  "manifestSha256": "4615aa5a2ac71134d44b5c8569a821b9dece1bbdb90dd6b12593935ec72dce8d",
  "formalPass": false,
  "buildOrDeploymentPerformed": false
}
```

These are the preserved English edition's counts, not the separate M3
64-criterion assessment. Its `formalPass: false` is retained as reported.

The first integrity run, made after installing the full Python requirements,
failed its file-membership comparison. Diagnosis found **13 extra generated
PARI packaging files**, zero changed/missing existing edition artifacts, and no
change to any of the 1,528 addon artifacts. The package's ignored `build/` and
`src/mathscope_p7_pari.egg-info/` directories were counted by the historical
verifier. Removing only those task-generated staging directories, after checking
they contained no tracked files, restored the exact manifest match. The
installed virtual environment was unaffected. No manifest was regenerated and
no original evidence was replaced.

## What this update does not establish

The licensing review documents the identified provenance and exceptions; it
does not certify a complete legal chain of title. See [LICENSING.md](LICENSING.md).
The numerical examples establish their stated floating-point checks. The source
integrity checks establish consistency with preserved manifests. Neither is a
new proof of the repository's open mathematical obligations.

The update preserves the main branch's M3 **56/64** assessment and its eight
remaining original requirements. It does not claim a fresh run of every archived
experiment, the full upstream Navier–Stokes build, every Lean package, all browser
interactions, or a new backend deployment verification. Historical toolchain
layout dependencies in some M1 audit drivers remain documented limitations.
