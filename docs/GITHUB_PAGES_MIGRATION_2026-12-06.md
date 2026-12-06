# MathScope v0.3.1 GitHub Pages migration — 2026-12-06

## Deployment status

**Source migration and local verification are complete; live Pages activation
and remote service-origin verification are still pending.** The intended URL is
<https://leegahuyn.github.io/MathScopeCompute/>, with Korean at
<https://leegahuyn.github.io/MathScopeCompute/ko/>. Do not interpret these target
addresses as proof that a deployment has completed.

The GitHub connector can update this public repository, but does not expose a
Pages administration action. The browser session is signed out of GitHub, so
the initial **Settings → Pages → Source: GitHub Actions** step needs the
repository owner's authenticated browser session. Render's connector also
requested reconnection before its service environment can be inspected or
updated. No plan upgrade, domain purchase, or API-provider charge was made.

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
- Generated JavaScript syntax was parsed, and all 24 payload hydrators were
  executed in a restricted Node context; every resulting payload matched its
  original bytes. This includes the main page's 23 data nodes and Picard data.
- Existing language, AI-choice, isolated AI workspace, and CPU-renderer tests
  passed. The CPU smoke uses actual pinned Three.js geometry/camera math with
  a mocked Canvas2D context; it is not a browser raster or mobile-device test.
- **91 targeted Python tests passed**, covering compute/API behavior, job
  ownership/capacity, the old/new compute origins, and continued rejection of
  GitHub Pages requests to the credential-handling AI API.

The cloud browser cannot reach the local preview server. Consequently the new
Pages URL's actual rendering, EN/KO interactions, downloads, and HTTP headers
must be checked after activation. No real provider API key was used, no paid
AI completion was sent, and no fresh Lean compilation is claimed here.

## Remote execution and remaining cutover checks

The compute source defaults and `render.yaml` now allow the exact browser
origin `https://leegahuyn.github.io`, while retaining the original
WebsitePublisher origin during transition. A preexisting Render environment
value overrides the Python default, so live CORS must be checked after the
environment synchronizes or is updated.

Before cutover, compute preflight from the Pages origin returned **400**, and
the separate Lean service's `/health` returned **403 origin denied**. The
existing WebsitePublisher Lean origin remained accepted. Add the exact new
origin to the effective allowlist of both services and redeploy; retain their
existing URLs. Inspect the live Lean build/start configuration before changing
it, because the historical exported server is not a complete copy of its
current implementation.

The AI API's origin policy stays separate: both IDE origins remain denied.
Users who choose AI open the existing Render AI workspace, which sends
same-origin requests only after their explicit action.

Browser storage is origin-specific. Existing local research sessions do not
automatically move from WebsitePublisher to GitHub Pages. Users should export
sessions on the original site and import them on the new one. The original
site remains available until the new deployment and service links are verified.

Search metadata makes the site eligible for crawling; it does not confirm
Google or Bing indexing. The project-path sitemap is valid, but only an
origin-root `robots.txt` controls crawling. Some preserved research JavaScript
resources exceed Google's per-resource fetch limit, so the new small entry
and its project summary are the crawler-facing content; complete research
module execution by a search renderer is not guaranteed. No Search Console
ownership verification or indexing submission has been recorded.
