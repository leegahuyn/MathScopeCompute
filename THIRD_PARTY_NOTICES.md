# Third-party notices and licensing scope

Except for the separately licensed and archival materials described here, the
original MathScopeCompute software and its accompanying project documentation
are licensed under the [MIT License](LICENSE). This grant covers rights held by
the MathScopeCompute contributors. Existing third-party copyright notices and
licenses remain applicable, including when source is copied or embedded in
another file.

The intended original scope includes `app/`, `tests/`, `formal/`, `tools/`, the
new `examples/`, project configuration and documentation, and original software
and documentation under `research-ide/`, subject to the exceptions below. The
license is added with this update; previous releases are not represented as
having already carried the new MIT grant.

## 1. Apache-2.0 sources

The full [Apache License 2.0](LICENSES/Apache-2.0.txt) is retained at the root for
convenience. The original source headers and the preserved license under
[`official-repo`](research-ide/mathscope-m1/navier/sources/official-repo/LICENSE)
remain authoritative for the identified upstream material.

### OpenAI NavierStokesAndEuler

The recorded upstream is [openai/NavierStokesAndEuler](https://github.com/openai/NavierStokesAndEuler)
at commit `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`. Its preserved license file has
SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.
The [pinned source inventory](research-ide/mathscope-m1/navier/official-validation/pinned-source-inventory.json)
records original paths and hashes. The following 34 Lean files match entries in
that recorded inventory byte for byte; this is an internal provenance check,
not a claim of a fresh independent upstream download.

| Local directory | Identified upstream files |
| --- | --- |
| `research-ide/mathscope-m1/navier/sources/official-repo/NavierStokes/` | `AnalyticCoefficientBounds.lean`, `AxisContraction.lean`, `AxisModelBounds.lean`, `AxisOperators.lean`, `AxisResolvent.lean`, `AxisWeightEstimates.lean`, `Flatness.lean`, `NaturalAxisBridge.lean`, `NaturalAxisCoefficients.lean`, `NaturalAxisData.lean`, `ProblemStatement.lean` |
| `research-ide/mathscope-m1/navier/official-validation/` | `OfficialComparatorSolution.lean` (upstream `NavierStokes/ComparatorSolution.lean`) |
| `research-ide/mathscope-m1/navier/followup-20261010-same-datum-axis/independent-review/formal-route-review-001.inputs/` | `AnalyticCoefficientBounds.lean`, `AnalyticPrimitive.lean`, `AxisContraction.lean`, `AxisOperators.lean`, `AxisResolvent.lean`, `NaturalAxisBridge.lean`, `NaturalAxisCoefficients.lean`, `OutgoingSchedule.lean`, `OutgoingTail.lean`, `PressureDatum.lean`, `SchedulePressure.lean` |
| `research-ide/mathscope-m1/navier/followup-20261010-symbolic-gluing/independent-review/formal-components-review-001.inputs/original/` | `AnalyticCoefficientBounds.lean`, `AnalyticPrimitive.lean`, `AxisContraction.lean`, `AxisEvaluation.lean`, `AxisReference.lean`, `NaturalAxisBridge.lean`, `NaturalAxisCoefficients.lean`, `NaturalAxisData.lean`, `OutgoingSchedule.lean`, `OutgoingTail.lean`, `PressureDatum.lean` |

The mixed review directories also contain MathScope material. This list identifies
the copied Lean files; it does not attribute every neighboring file to OpenAI.

### mathlib, Comparator, and Lean runtime sources

The following files retain their existing Apache-2.0 headers:

| Local file | Retained attribution |
| --- | --- |
| `research-ide/mathscope-m1/navier/official-validation/CacheEntryExplicit.lean` | Copyright 2023 Arthur Paulino; authors Arthur Paulino, Jon Eugster, Marcelo Lynch; adapted from mathlib `Cache/Main.lean` |
| `research-ide/mathscope-m1/navier/followup-20261010-n1-final/comparator-auditor-inputs/original-Comparator-Main.lean` | Copyright 2025 Lean FRO, LLC; author Henrik Böving |
| `research-ide/mathscope-m1/navier/followup-20261010-same-datum-axis/formal-input-producer/replay-independent-audit/attempts/0001/snapshots/OfficialImport.lean` | Copyright 2019 Microsoft Corporation; authors Leonardo de Moura, Sebastian Ullrich |
| Same snapshot directory: `OfficialPath.lean` | Copyright 2019 Microsoft Corporation; authors Leonardo de Moura, Sebastian Ullrich |
| Same snapshot directory: `OfficialShell.lean` | Copyright 2025 Lean FRO; authors Leonardo de Moura, Mac Malone |

`CacheEntryExplicit.lean` is **modified upstream source**. It replaces `CacheM.run`
environment autodetection with `ReaderT.run` using a pinned source-path context.
The preserved [change record](research-ide/mathscope-m1/navier/official-validation/cache-entry.json),
[diff](research-ide/mathscope-m1/navier/official-validation/cache-entry.diff), and
[audit](research-ide/mathscope-m1/navier/official-validation/AUDIT.md) describe the
modification. The recorded original SHA-256 is
`35d03393e763050c23a918b4f3ca513f3c86492c07d589ba4d2164586b5b8cf7`; the adapted
file's SHA-256 is
`f594e7aba0f1d4f3982513664517eaca3993522b5190858dd24f34e44d347620`.

The [Comparator audit pins](research-ide/mathscope-m1/navier/followup-20261010-n1-final/comparator-auditor-inputs/pins.json)
record mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0`, Comparator
`19e111e2141cf333c7daff0f64c5f24acc91dd2e`, and Lean core
`6a10ac8c22beadecabdbb0919c2b50214762f91d`. File-level notices and the corresponding
upstream terms also apply to copies or embedded source in JSON, browser bundles,
logs, or other generated artifacts, wherever located.

## 2. PARI/GP runtime package: GPL-2.0-or-later

The entire existing [`research-ide/mathscope-m3/p7/pari_runtime/`](research-ide/mathscope-m3/p7/pari_runtime)
package retains its declared **GPL-2.0-or-later** license. Its
[`pyproject.toml`](research-ide/mathscope-m3/p7/pari_runtime/pyproject.toml) is not
relicensed by the root MIT file. A copy of [GNU GPL version 2](LICENSES/GPL-2.0-or-later.txt)
is provided; the package's “or later” declaration remains in effect.

The recipe obtains PARI/GP 2.19.0 from a pinned source archive, SHA-256
`f317b9722eb5d9094a60303774f066f3a83e3ec1f170be8546c44d7583f30b6d`, and preserves
upstream `COPYING` and `LICENSE` as `PARI-COPYING` and `PARI-LICENSE` in its built
package. The reviewed checkout contains the recipe/package source, not a tracked
PARI binary, wheel, or source archive. Redistributors of a built package must
retain its upstream notices and comply with its GPL terms, including applicable
corresponding-source obligations. See the [PARI FAQ](https://pari.math.u-bordeaux.fr/faq.html).

## 3. Historical and externally authored material

The new root MIT file does not grant a blanket license over historical source
archives, compressed snapshots, screenshots, run logs, compiled Lean `.olean`
artifacts, externally authored excerpts, or other third-party material. These
retain their recorded provenance and applicable terms, wherever stored.
Relevant historical locations include `research-ide/archive-members/`,
`research-ide/**/evidence/`, `research-ide/**/history/`, and
`research-ide/**/original-build-release-snapshots/`.

This exclusion does not assert that those artifacts are prohibited or have no
license. It avoids claiming rights beyond those identified for the project.
Original project source may coexist with third-party content inside an archive;
the applicable source notices continue to govern that content. Refer to the
artifact's manifest and upstream source before redistribution.

The new numerical example scripts, their explanatory documentation, and the
project-generated JSON receipts in `examples/reference-results/` are part of the
original MIT-licensed additions. They contain numeric comparisons, environment
metadata, and hashes, not copies of dependency source.

## 4. Separately obtained dependencies

Dependencies retain their own licenses. Installing this project does not
relicense Python packages, native libraries, Node.js, Lean, mathlib, Comparator,
lean4export, Landrun, nanoda, or other external toolchains under the root MIT
license. Consult the exact installed distribution's metadata and license files,
especially for packages bundling native libraries or optional modules.

In particular, do not assume all dependencies are MIT: GUDHI documents differing
terms for some dependencies/modules on its [licensing page](https://gudhi.inria.fr/licensing/),
and the project records native-library licensing for python-flint in the
[P7 backend preparation notes](research-ide/docs/M3_P7_BALL_BACKEND_PREPARATION_KO.md).

## 5. Preserved historical notices

[`research-ide/THIRD_PARTY_NOTICES.md`](research-ide/THIRD_PARTY_NOTICES.md) describes
the earlier English edition as delivered, before this root licensing addition.
It and the historical archives/manifests are preserved unchanged. Its statement
that no repository-wide MathScope license had been supplied describes that
earlier edition; this update provides the scoped license explained above.

See [docs/LICENSING.md](docs/LICENSING.md) for the review method and its limits.
