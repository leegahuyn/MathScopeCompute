# MathScope v0.3.1 GitHub Pages migration — 2026-12-06

## Deployment status

**The full public website is deployed and verified on GitHub Pages. The live
Python and Lean origin settings were subsequently updated, with 22 focused
HTTP/WebSocket checks passing. Interactive cloud Lean LSP remains on an
infrastructure HOLD after an observed 512 MB memory failure.** See the
[later cutover record](GITHUB_PAGES_CUTOVER_2026-12-06.md) for the service,
browser, and Google Search Console outcomes. Times use Asia/Seoul
(KST, UTC+09:00).

- English default: <https://leegahuyn.github.io/MathScopeCompute/>
- Korean: <https://leegahuyn.github.io/MathScopeCompute/ko/>
- Migration: [merged PR #37](https://github.com/leegahuyn/MathScopeCompute/pull/37),
  merge commit `ca22cb97fdb8e4b717777ccdd1a2662b7a4601e4`.
- Production deployment: [successful Pages run 47609623026](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47609623026).
- Main-branch validation: [MathScopeCompute CI 47609623036](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47609623036)
  and [M3 P7 continuation 47609623032](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47609623032)
  both completed successfully.

After the owner signed in, **Settings → Pages → Source: GitHub Actions** was
enabled and the deployed site was tested anonymously and in a real browser.
The repository's About website now points to the Pages address.

At **2026-12-06 13:52 KST**, Render's connector still required reauthentication,
the compute service rejected the Pages origin with HTTP 400, and the separate
Lean service rejected it with HTTP 403. This dated observation describes the
initial migration state. The live origin settings were later corrected and
rechecked, as recorded below. No plan upgrade, domain purchase, or paid AI
request was made during this cutover.

## Complete source inventory

The export records **5 public pages, 51 public assets, and zero private assets**.
All 56 files are in `web/site-source`, with exact byte sizes and SHA-256 values
in `export-manifest.json`. GitHub Actions imported the verified snapshot into
the migration branch in [successful run 47599263977](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47599263977).

| Original page | Functional Pages route |
| --- | --- |
| `v0.3.1.html`, the original landing page | `/MathScopeCompute/`, `/MathScopeCompute/v0.3.1.html`, and `/MathScopeCompute/ko/` |
| `v0.3.1-en.html` | `/MathScopeCompute/v0.3.1-en.html` (historical English edition) |
| `index.html` | `/MathScopeCompute/stable-v0.2.1.1.html` |
| `desktop-source.html` | `/MathScopeCompute/desktop-source.html` |
| `m3-picard-audit.html` | `/MathScopeCompute/m3-picard-audit.html` |

Fourteen fragment assets were public in the asset inventory but their direct
CDN URLs returned 403. They were read through WebsitePublisher's official asset
API, then independently matched to unique, exact byte ranges already present
in the public main HTML. The importer reconstructs those public expansions;
it does not bypass the CDN response or retrieve private content.

All original assets remain unchanged. The five original HTML responses are
downloadable as `.html.txt` files under `archive/websitepublisher/pages`, so
opening an original snapshot does not run obsolete platform scripts. The
functional converted pages use local asset paths. Adapted desktop/cloud
bootstrap files are separate runtime copies with explicit transformations and
source/output hashes in `migration-manifest.json`.

The original desktop `source-manifest.json` is historical: its older native
acceptance entry already differs from the current exported script. It remains
unchanged as provenance. The migration manifest describes the actual exported
and adapted bytes. Likewise, the exported cloud server is an older C014 source
kit; it must not silently replace the current live Lean service.

## What changed

The builder externalizes executable scripts while preserving classic/module
types and source order. It keeps each JSON/octet-stream data node's original
ID, type, attributes, and exact text, restoring its bytes synchronously before
its consumer runs. Mathematical algorithms, worker source, recorded evidence,
OPEN/HOLD statuses, and proof claims are not rewritten.

The first HTML response is approximately **519 KB**, reduced from the original
31,355,487-byte response. Large research modules and their data still exist as
separate files; this is separation, not removal of research content. The build
adds a visible localized project summary, exact product name, descriptions,
canonical URLs, reciprocal English/Korean links, a sitemap, and `llms.txt`.
WebsitePublisher's injected loader, visitor beacon, translation guard, and
branding overlay are absent from the new functional pages.

CPU preferences, language selection, and AI opt-in behavior remain intact.
The isolated AI workspace still owns credential entry and provider requests.
No key, prompt, or user research session is copied into the public repository.

## Verification performed

- Every exported source file and every preserved asset passed byte-size and
  SHA-256 verification; all 14 fragment reconstructions matched their official
  exports exactly. Importer checks also rejected tampering and unsafe paths,
  hosts, redirects, and extra source files.
- The static checker passed 8,408 checks covering source integrity, declared-only code changes,
  exact payload hydration, UI IDs/control counts, local dependency paths,
  script order, metadata, attribution files, and sitemap locations.
- All 86 generated JavaScript files were parsed, and all 24 payload hydrators were
  executed in a restricted Node context; every resulting payload matched its
  original bytes. This includes the main page's 23 data nodes and Picard data.
- Existing language, AI-choice, isolated AI workspace, and CPU-renderer tests
  passed. The CPU smoke uses actual pinned Three.js geometry/camera math with
  a mocked Canvas2D context; it is not a browser raster or mobile-device test.
- **91 targeted Python tests passed**, covering compute/API behavior, job
  ownership/capacity, the old/new compute origins, and continued rejection of
  GitHub Pages requests to the credential-handling AI API.

### Published-site verification

Anonymous HTTP verification made **93 requests**: 92 returned HTTP 200. The
sole HTTP 404 was the account-origin `https://leegahuyn.github.io/robots.txt`,
which is not a file in this project site. All seven functional page variants,
all eight sitemap destinations, the archive, license page, and `llms.txt`
were accessible. Every one of the 51 original assets and six adapted runtime
assets matched its expected size and SHA-256. No audited response sent an
`X-Robots-Tag` exclusion; the main English and Korean pages contain
`index,follow`, correct canonicals, and reciprocal language alternates.
The raw HTML archives use `text/plain`.

Real browser checks on the deployed site confirmed:

- The first visit opens the English AI-choice screen with the exact product
  name **MathScope v0.3.1**. **No** opens manual CPU mode. **Yes** offers
  provider selection and forms the existing isolated AI-workspace link.
- Selecting Korean moves to `/MathScopeCompute/ko/`, sets the page language
  and canonical URL correctly, and shows the Korean AI-choice screen after
  reload. English can be selected again.
- The 3D S³ geometry panel renders a point sphere using CPU projection.
- The browser's Stage 2 PDE → Spectrum → 3D vertical slice ran at N = 16 and
  reported `maxDiscreteResidual = 1.6342482922482304e-13` and
  `maxGridError = 0.002826502882343318`, with acceptance PASS. This is a
  bounded numerical example, not a proof of a broader mathematical claim.
- The browser error-log filter for `leegahuyn.github.io` returned no entries
  during these interactions.

See [the structured live verification record](evidence/github-pages-live-2026-12-06.json)
for the HTTP audit scope. These initial migration checks do not assert complete
mobile coverage or execution of every research module. No real provider API
key was used and no paid AI completion was sent. Later C014 and LSP browser
observations have their own scope in the [cutover record](GITHUB_PAGES_CUTOVER_2026-12-06.md);
neither record claims fresh arbitrary Lean proof compilation.

## Remote execution: initial failure and later correction

The compute source defaults and `render.yaml` allow the exact browser origin
`https://leegahuyn.github.io`, while retaining the original WebsitePublisher
origin during transition. A preexisting Render environment value overrode the
Python default, which is why the source update alone did not complete access.

The initial bounded checks at **2026-12-06 13:52 KST** recorded:

| Service request from `https://leegahuyn.github.io` | Observed response |
| --- | --- |
| `OPTIONS https://mathscope-compute.onrender.com/v1/run` | HTTP 400, `Disallowed CORS origin` |
| `GET https://mathscope-cloud-lean.onrender.com/health` | HTTP 403, `{"error":"origin denied"}` |

After account access was restored, the effective allowlists of both existing
Render services were updated to include `https://leegahuyn.github.io`, keeping
the prior WebsitePublisher origin. A URL path such as `/MathScopeCompute/` is
not part of an origin. The existing deployed Python source remained at
`bd44bb4658dda5b7065672723520efb22470dd53`; the separate live Lean source remained
at `3e3eb489aebcf9ed8d56ce1b444fd709dff89523`. The historical exported Lean server
was not substituted for the live implementation.

The subsequent **22 focused checks passed**: 10 compute HTTP checks, eight
Lean HTTP checks, three WebSocket origin cases, and one WebSocket cleanup
health check. They establish the observed origin, transport, and access-control
behavior; they do not execute a numerical workload or prove a mathematical
claim. The [cutover record and receipts](GITHUB_PAGES_CUTOVER_2026-12-06.md#evidence-records)
give the exact requests and results.

The later browser C014 Final Verify showed
`SUCCESS / SUPPORTED / FORMAL / CURRENT / UNCONDITIONAL` for its existing pinned
build artifact. A separate live LSP session initialized and reported zero
diagnostics, then Render reported memory use above 512 MB at **14:18 KST**.
The service recovered and cleanup showed zero sessions at **14:20:24 KST**.
Interactive cloud LSP remains **experimental / infrastructure HOLD**; a
successful connection or health response is not a stability guarantee.

The AI API's origin policy stays separate: both IDE origins remain denied.
Users who choose AI open the existing Render AI workspace, which sends
same-origin requests only after their explicit action.

Browser storage is origin-specific. Existing local research sessions do not
automatically move from WebsitePublisher to GitHub Pages. Users should export
sessions on the original site and import them on the new one. The original
site remains available for those exports.

During the initial migration, all five old WebsitePublisher pages received a
bilingual notice with English/Korean Pages links; secondary pages also linked
to their matching migrated route. Those initial notices described the then
pending cloud-service step and session export/import. HTTP verification
confirmed that each original page response changed only by the inserted
banner, with no forced redirect. The immutable GitHub source snapshot predates
the notices. The [initial transition verification record](evidence/websitepublisher-cutover-2026-12-06.json)
records their page and banner hashes. Later notice updates are recorded
separately in the [final cutover record](GITHUB_PAGES_CUTOVER_2026-12-06.md).

| Original page | Version after the initial migration notice |
| --- | --- |
| `v0.3.1.html` | 157 / `03a9ecdf` |
| `v0.3.1-en.html` | 7 / `11904881` |
| `m3-picard-audit.html` | 2 / `4bc570ac` |
| `index.html` | 32 / `01d549d0` |
| `desktop-source.html` | 7 / `b942976e` |

Search metadata makes the site eligible for crawling; it does not confirm
Google or Bing indexing. The project-path sitemap is valid, but only an
origin-root `robots.txt` controls crawling. Some preserved research JavaScript
resources exceed Google's per-resource fetch limit, so the new small entry
and its project summary are the crawler-facing content; complete research
module execution by a search renderer is not guaranteed.

Later on **2026-12-06**, Search Console ownership was verified with the published
HTML tag, and indexing requests for the English and Korean entry pages were
accepted. The eight-URL sitemap was submitted and resubmitted once after a
successful Google live fetch at **14:16:27 KST**. Its report still showed
**Couldn't fetch / 0 discovered pages** at the recorded check. These are
separate outcomes: ownership and accepted requests do not confirm sitemap
processing, crawling, or indexing. See the [Search Console cutover record](GITHUB_PAGES_CUTOVER_2026-12-06.md#google-search-console).
