# Licensing scope and provenance review

## Decision

The original MathScopeCompute software and its accompanying project
documentation are offered under the [MIT License](../LICENSE), subject to the
specific exceptions in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
The project owner requested an MIT or Apache-2.0 licensing update. MIT was chosen
as the simple permissive grant for the project's original material; existing
third-party terms are retained rather than replaced.

| Material | Treatment in this update |
| --- | --- |
| Original application, tests, tools, project documentation, configuration, and researcher examples | MIT, to the extent the MathScopeCompute contributors hold the rights being granted |
| Original source/documentation in the research workspace | Same scoped MIT grant, subject to file-specific and embedded-content exceptions |
| Identified OpenAI, mathlib, Comparator, and Lean source | Preserve Apache-2.0 headers, attribution, license text, and modification records |
| Existing PARI runtime recipe/package | Preserve its declared GPL-2.0-or-later scope |
| Historical archives, compiled proof artifacts, media, external excerpts and embedded upstream content | Retain recorded provenance and applicable terms; no blanket MIT relicensing |
| Installed or downloaded dependencies | Their own licenses continue to apply |

The full standard MIT text is kept unmodified apart from the copyright line.
Scope explanations live in the README and notices, not inside the license text.
This update does not claim earlier releases already carried a repository-wide
MIT license, or that all dependencies are MIT-compatible in every distribution
configuration.

## What was reviewed

The source review used commit
`50e3a6262faf0b4844356ce06af6fb28d83afcf8` as its baseline, with **10,831 tracked
files**, and was documented on **2026-12-06 (Asia/Seoul)**. It examined existing
license files, source headers, dependency metadata, pinned-source inventories,
copied Lean inputs, archive member listings, and historical notices.

The review identified 34 Lean files byte-identical to entries in the recorded
OpenAI upstream inventory, plus five other Apache-noticed source files. The
root notices enumerate their locations. One of those five,
`CacheEntryExplicit.lean`, is an explicitly recorded mathlib adaptation; its
change record and original copyright header remain intact.

The existing PARI package declares GPL-2.0-or-later. Its build recipe fetches a
checksum-pinned source archive and copies upstream license files into build
output. No PARI executable, wheel, or source archive was tracked at the baseline.

The tracked baseline contained no PDF or `.whl`, `.so`, `.dll`, `.exe`, `.a`, or
`.o` files. It did contain 32 `.olean` files, 16 ZIP archives, one TAR.GZ archive,
163 `.gz` files, 170 PNG images, and 151 JPG images. All 17 ZIP/TAR member lists
were inspected for bundled papers, runtime libraries/executables, wheels, and
license filenames. A bounded scan of readable archive source/document members
did not reveal additional license headers. These checks are an inventory and
provenance review, not a full originality analysis of every archived byte.

## Limits and preservation

Repository access and Git author metadata do not establish every contributor's,
employer's, or contracting party's rights. The checkout was shallow, and this
review did not inspect private agreements or independently authenticate every
historical artifact. The grant therefore covers rights held by the project
contributors, with known external material explicitly excepted. It is not a
certification that every file has a complete chain of title.

No historical research source, acceptance criterion, evidence receipt, pinned
manifest, or existing third-party notice was rewritten to make the licensing
addition appear to predate this update. Copied upstream source remains distinct
from original MathScope work and from contributions accepted by an upstream
project. Merely including or verifying upstream code does not demonstrate that
MathScope's author contributed that code upstream.

If additional provenance or a conflicting right is identified, report the exact
file and source through a repository issue so the scope or attribution can be
corrected. When distributing binaries, dependency bundles, or historical
archives, check the applicable component terms rather than relying on the root
license alone.

## Source references

- [Open Source Initiative: MIT License](https://opensource.org/license/mit)
- [Apache Software Foundation: Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
- [GNU General Public License version 2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
- [PARI/GP licensing FAQ](https://pari.math.u-bordeaux.fr/faq.html)
- [GUDHI licensing](https://gudhi.inria.fr/licensing/)
- [Preserved research-edition notices](../research-ide/THIRD_PARTY_NOTICES.md)
- [Exact local exception list](../THIRD_PARTY_NOTICES.md)
