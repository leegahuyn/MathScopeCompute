# MathScope v0.3.1 service and search cutover — 2026-12-06

## Current outcome

The complete public website is on GitHub Pages, with [English as the default](https://leegahuyn.github.io/MathScopeCompute/)
and a [Korean route](https://leegahuyn.github.io/MathScopeCompute/ko/). Both
existing Render services now accept the Pages origin. C014 Final Verify
returned its supported formal result for the existing pinned build.
Interactive cloud Lean LSP remains **experimental / infrastructure HOLD**
after an observed memory failure on the 512 MB instance.

Google Search Console ownership is verified and English/Korean indexing
requests were accepted. Google fetched the sitemap successfully in a live
test, but the Sitemaps report still showed **Couldn't fetch / 0 discovered
pages** at the recorded check. Processing and search indexing are unconfirmed.

All times below are **2026-12-06, Asia/Seoul (KST, UTC+09:00)**. This report
updates the [initial migration record](GITHUB_PAGES_MIGRATION_2026-12-06.md)
while preserving its dated observations and the original website snapshot.

## Render origin update and 22 focused checks

The **13:52** origin failures in the initial report were resolved by updating
the effective settings of the existing services after account access was
restored. Both now accept `https://leegahuyn.github.io`; `/MathScopeCompute/`
is a path, not part of an origin. The prior
`https://project29770.websitepublisher.ai` origin was retained.

| Service | Existing deployed source, unchanged by the origin update |
| --- | --- |
| [Python](https://mathscope-compute.onrender.com) | [MathScopeCompute](https://github.com/leegahuyn/MathScopeCompute), `main`, `bd44bb4658dda5b7065672723520efb22470dd53` |
| [Lean](https://mathscope-cloud-lean.onrender.com) | [mathlib4](https://github.com/leegahuyn/mathlib4), `mathscope-cloud-lean`, `3e3eb489aebcf9ed8d56ce1b444fd709dff89523` |

The historical exported Lean server did not replace the live implementation.
No paid plan upgrade, domain purchase, or paid AI completion was performed.

| Check group | Time (KST) | Result and scope |
| --- | --- | --- |
| Compute HTTP | 14:09:43–14:10:02 | **10/10**: Pages health/preflights, retained old origin, ownership boundary, unrelated-origin denial, isolated AI policy and headers |
| Lean HTTP | 14:12:47–14:12:58 | **8/8**: Pages/old-origin health, metadata and preflights accepted; unrelated origin denied |
| Lean WebSocket and cleanup | 14:13:18–14:13:42 | **4/4**: Pages and old-origin upgrades accepted, unrelated origin refused, final session count zero |

These **22 checks** test transport and access-control behavior. They created no
numerical job, submitted no Lean document, and establish no mathematical proof.
Accepted WebSocket probes received their initial session descriptor and
closed without LSP initialization. The unrelated-origin attempt surfaced HTTP
502 from the hosting path; the tested condition was refusal to upgrade.
Lean toolchain, environment hash, and dependency lock matched the baseline.

The AI API's separate origin boundary remains intact: a direct Pages-origin
AI request returned 403, and an empty same-origin workspace request returned
422 before any provider call. Users still choose whether to use AI and enter
their own provider credentials only in the
[isolated workspace](https://mathscope-compute.onrender.com/v1/ai/workspace).
Manual browser CPU use requires no API key. The receipts are linked below.

## Actual browser verification

### Fixed C014 result

At approximately **14:19–14:20** (no exact second recorded), the live Pages
C014 Final Verify displayed
`SUCCESS / SUPPORTED / FORMAL / CURRENT / UNCONDITIONAL`.
This applies to the **existing pinned build artifact**, with source SHA-256:

```text
fe8d8e01ba0a3f8e53443e0364461d71ba4beb46cd8c95991bfe3226decdef22
```

The deployed source, environment, and dependency lock were unchanged, and the
semantic-review checkbox was not altered. This is not fresh arbitrary proof
compilation or completion of broader research obligations.

### Cloud LSP remains on infrastructure HOLD

| Time (KST) | Direct browser or Render observation |
| --- | --- |
| 14:15:15 | Initialization request received |
| 14:16:31 | Initialization response, followed by document open |
| 14:16:32 | Diagnostics published with count zero |
| 14:18, minute precision | Render reported memory use above 512 MB; the service restarted and recovered |
| 14:20:24 | Cleanup health returned HTTP 200, zero LSP sessions, no running verification, and an empty queue |

Zero diagnostics is not new formal evidence. Initialization and the service's
`lspReady` flag do not establish sustained stability within 512 MB. The LSP
session was stopped after recovery, the existing plan was retained, and the
current status is **experimental / OOM infrastructure HOLD**. The final Pages
build adds an English/Korean memory notice with a local desktop-source link.

## Google Search Console

The URL-prefix property is `https://leegahuyn.github.io/MathScopeCompute/`.
Ownership verification succeeded through the HTML tag published in commit
[`93066c530392c66bb32c18f3a42430f1bd0f1b0d`](https://github.com/leegahuyn/MathScopeCompute/commit/93066c530392c66bb32c18f3a42430f1bd0f1b0d),
with successful [Pages run 47611271267](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47611271267)
and [CI run 47611271286](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47611271286).
Retain `web/pages/search-console.json` across future deployments for ownership
rechecks. No analytics tag was added.

| Console observation | Recorded outcome |
| --- | --- |
| English root and Korean `/ko/` indexing requests | Accepted, one request for each page |
| [Eight-URL sitemap](https://leegahuyn.github.io/MathScopeCompute/sitemap.xml) | Submitted, then resubmitted once after the successful live fetch |
| Google's sitemap live test at **14:16:27** | Crawl allowed: Yes; page fetch: Successful; indexing allowed: Yes |
| Sitemaps report after resubmission | **Couldn't fetch / 0 discovered pages**; processing success unconfirmed |
| Manual Actions and Security Issues reports | Both showed no detected issues |

The independent anonymous check at **14:14** also returned direct HTTP 200,
`application/xml`, and valid 784-byte XML containing eight unique absolute
HTTPS URLs within the property. Its SHA-256 remained:

```text
b1de2c453cc37a0a37ef3ef44082f042c9717ba95b378612a8f4ec2e4d3f7062
```

The host-root `https://leegahuyn.github.io/robots.txt` returned 404, which Google
treats as no robots file and no crawl restrictions. See the official
[robots.txt HTTP-status guidance](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec).
Google says some sitemap fetch failures are transient and retries for a few
days; its [Sitemaps report guidance](https://support.google.com/webmasters/answer/7451001?hl=en)
describes the separate fetch and processing diagnostics. The cause of this
report's error remains unconfirmed. Successful direct and live Google fetches
gave no concrete reason to rewrite the XML. Review the next report status and
expanded error details; accepted requests do not guarantee crawling, indexing,
ranking, or a completion time.

## WebsitePublisher notices and session migration

All five previous pages now identify GitHub Pages as the official destination
and distinguish the available CPU/Python/pinned-C014 features from the cloud
LSP memory hold. Verification at **14:23:24** found HTTP 200 for all five and
exactly two status-text substitutions per notice, one in each language.
Outside-banner bytes, existing links, and session export/import instructions
were unchanged; no new redirect was added.

| Previous page | Final notice version / version hash |
| --- | --- |
| `v0.3.1.html` | 158 / `5fdb88ed` |
| `v0.3.1-en.html` | 8 / `b419603c` |
| `m3-picard-audit.html` | 3 / `745e5534` |
| `index.html` | 33 / `f51dbba2` |
| `desktop-source.html` | 8 / `8c13d49c` |

The old site remains available for session exports. Browser storage does not
move between origins automatically: export on WebsitePublisher, then import
on Pages. The GitHub snapshot still preserves the five original pages and 51
assets from before the notices; its historical research evidence is unchanged.

## Cutover build validation

The presentation change passed **8,420 static checks**, including 12 additional
local-link checks introduced by the memory notice. Only generated
`index.html`, `ko/index.html`, `v0.3.1.html`, and `migration-manifest.json`
changed. All **56 original source files**, preserved assets, adapted runtime
files, scripts, and payloads remained byte-identical. These are build and
integrity checks; browser/service and formal claims retain the scopes above.

## Evidence records

| Record | Scope |
| --- | --- |
| [baseline.json](github-pages-cutover-2026-12-06/baseline.json) | Pre-update public health and Lean metadata; excluded from the 22-check total |
| [compute-postdeploy.json](github-pages-cutover-2026-12-06/compute-postdeploy.json) | 10 compute/origin/AI-boundary HTTP checks |
| [lean-postdeploy.json](github-pages-cutover-2026-12-06/lean-postdeploy.json) | 8 Lean HTTP checks and metadata comparison |
| [lean-websocket-postdeploy.json](github-pages-cutover-2026-12-06/lean-websocket-postdeploy.json) | 3 WebSocket origin cases and 1 cleanup check |
| [lean-browser-verification.json](github-pages-cutover-2026-12-06/lean-browser-verification.json) | C014 UI result, LSP steps, memory failure, recovery, and cleanup |
| [google-search-console.json](github-pages-cutover-2026-12-06/google-search-console.json) | Ownership, accepted requests, live fetch, and unresolved sitemap report |
| [websitepublisher-final-notices.json](github-pages-cutover-2026-12-06/websitepublisher-final-notices.json) | Final five-page notice versions and exact response comparisons |
| [cutover-build-verification.json](github-pages-cutover-2026-12-06/cutover-build-verification.json) | Presentation checks and unchanged source/runtime bytes |

The [earlier live HTTP record](evidence/github-pages-live-2026-12-06.json)
remains the evidence for the initial 93-request Pages audit. Network checks,
actual browser interactions, source integrity, and a formal result for a
specific pinned declaration are recorded separately.
