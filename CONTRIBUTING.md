# Contributing to MathScopeCompute

The [README](README.md), [reproduction guide](docs/REPRODUCIBILITY.md), and
[formal verification guide](docs/FORMAL_VERIFICATION.md) explain the project
entry points and the limits of its mathematical claims.

## Report a problem or propose a change

Use the repository's [issues](https://github.com/leegahuyn/MathScopeCompute/issues)
or open a pull request. Include the Git commit, operating system, runtime and
dependency versions, command or input, expected behavior, actual output, and a
small reproduction where possible. Remove tokens, job credentials, and other
private data from logs before sharing them.

For a mathematical issue, include the exact definition, input domain, theorem
statement or numerical comparison, hypotheses, and evidence grade concerned.
This helps distinguish a code defect from a missing hypothesis or an
interpretation that exceeds the computation's scope.

## Development and useful checks

Use Python 3.12 for the documented Python environment and Node.js 24 or later for
the research workspace. Follow [REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) for
installation; the complete service and small examples have different dependencies.

- For service or adapter changes, run `python -m pytest -q` in the full service
  environment and add a focused regression check when behavior changes.
- For a new numerical example, state its analytic or independently computed
  reference, tolerance, expected result, environment, and limitations. Keep it
  small enough to run locally.
- For research-distribution changes, run `python3 tools/verify_english_release.py`
  from `research-ide/` and the relevant component checks. Do not refresh hashes
  simply to hide an unexplained change to preserved evidence.
- For Lean claims, use the pinned compiler and dependencies, retain the exact
  target type and axiom report, and distinguish a new run from archived output.
  A static source check is not a compiler run.

## Preserve evidence and attribution

Write new experimental output to a fresh directory. Keep failed attempts,
negative controls, original acceptance criteria, and the inputs needed to replay
a claim. Do not replace an original requirement with an easier test and report
the original requirement as passed.

Preserve file-level copyright headers, third-party licenses, and the source of
copied or adapted code. Describe modifications to external source. The root
[MIT license](LICENSE) applies within the scope explained in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [LICENSING.md](docs/LICENSING.md).
Do not add material you lack permission to contribute under its stated terms.

## Pull request description

Explain the concrete problem, what changes, how it was checked, and any remaining
limitation. For source or dependency updates, include provenance and the exact
revision. For research results, report the scope established by the evidence,
including failures or conditional assumptions that affect the result.
