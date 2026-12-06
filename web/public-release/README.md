# MathScope v0.3.1 public presentation layer

The full GitHub Pages distribution is built from
[`../site-source`](../site-source) using
[`tools/build_github_pages.py`](../../tools/build_github_pages.py). See the
[deployment guide](../../docs/GITHUB_PAGES_DEPLOYMENT.md) and
[migration record](../../docs/GITHUB_PAGES_MIGRATION_2026-12-06.md). The
WebsitePublisher patch procedure below remains a historical reproduction path.

This directory contains the English/Korean presentation, CPU visualization and
optional AI onboarding used by the public WebsitePublisher workspace. It does
not replace the archived research distribution in `research-ide/`.

## Runtime behavior

- English is the initial language. `?lang=en` and `?lang=ko` select an explicit
  language. The language preference has its own localStorage key, independent
  of research sessions.
- The opening dialog asks whether to use AI. **No** immediately opens the manual
  workspace. **Yes** asks the user to select Anthropic or OpenAI and provides a
  link to a separate AI workspace on `mathscope-compute.onrender.com`. The
  WebsitePublisher IDE has no credential or prompt fields and sends no AI
  requests. Its handoff URL contains only the selected provider and language.
- In the separate workspace, the user enters a model and their own API key,
  reads the transmission notice, and explicitly sends a prompt. The key and
  prompt pass through MathScope's HTTPS gateway to the selected provider.
  The key stays in that page's private in-memory connection state, is cleared
  on disconnect or page exit, and is not placed in browser storage, URLs,
  source files or research exports. The page has no external scripts and uses
  a restrictive HTTP Content Security Policy. The public IDE link uses
  `noopener noreferrer`; the two pages do not exchange session data. See the
  [gateway contract and privacy boundary](../../docs/OPTIONAL_AI_GATEWAY.md).
- CPU is the default visualization mode. The basic S³/S²/T² view projects
  existing finite geometry with Canvas2D, limited to 2,400 sampled vertices and
  10 FPS. Its display does not establish a theorem or GPU-rendering success.
  P7/P8 use their existing Canvas2D paths; M2 uses its existing CPU dispatcher.
- Optional WebGL views remain available where supported. Some advanced views
  need a reload after changing the renderer preference. Their unsupported/HOLD
  states remain explicit, while independent numerical results and tables remain
  usable. The archived M1 AUTO renderer may probe WebGL before its existing CPU
  fallback; its source is preserved.
- Stage 3 starts in **BROWSER · reference** mode. Python server execution remains
  an explicit choice. Advanced Python and Lean workflows still use their
  existing servers when requested; this is not a full offline port of every
  research environment.

## Source and evidence protection

`locale.js` translates presentation text and safe labels, never script bodies,
input values, editors, JSON, source records, protected evidence displays or
machine statuses. It keeps originals for Korean restoration, handles dynamic
labels, and preserves implicit option values. Export functions continue to
serialize their original application state.

`locale.en.json` includes the reviewed UI catalog. Historical 56/64 and 57/64
records, the later live 62/64 record, OPEN obligations and final-field/M4 HOLD
boundaries retain their original scopes. Public availability is not research
acceptance.

`app.module.js` is the project-owned core browser module with a bounded CPU
display and WebGL capability checks. It is inlined only in the current v0.3.1
page. The shared CDN module used by archived workspaces is preserved.

## Reproduce the publication patch

Use the supplied offline builder with the exact pre-release HTML snapshot. The
builder checks every unique replacement anchor and refuses an already patched
or incompatible input. It emits the WebsitePublisher patch payload, a local
HTML candidate and an integrity manifest. It does not call a publication API.

```sh
python3 web/public-release/build_release.py \
  --base /path/to/v0.3.1-before-public-release.html \
  --outdir /tmp/mathscope-public-build
```

Apply the generated payload through WebsitePublisher only against its stated
base version/hash. Metadata and homepage selection are separate publisher
operations. A metadata update must preserve the content version guard.

To compare a saved public response to that baseline and reconstruction:

```sh
python3 web/public-release/verify_publication.py \
  --base /path/to/v0.3.1-before-public-release.html \
  --published /path/to/saved-public-response.html \
  --builddir /tmp/mathscope-public-build \
  --out /tmp/mathscope-publication-integrity.json
```

The verifier checks code/data and approved presentation changes offline. Its
metadata diagnostics separately report publisher changes, including generated
SEO fields. It does not execute the page or fetch remote script resources.

The original WebsitePublisher Free deployment allows direct public access but
forces `noindex` and does not supply a sitemap or `llms.txt`. The GitHub Pages
build instead generates its own indexable metadata, sitemap, and `llms.txt`
from the preserved source. It does not change WebsitePublisher's plan settings
or remove the original public site.

## Check the JavaScript presentation

From this directory, using Node.js 24 or later:

```sh
npm ci --ignore-scripts
npm run check
npm test
```

These checks cover locale restoration and protected research data, the
credential-free provider handoff, and CPU geometry with the actual pinned
Three.js math classes and a mocked Canvas2D context. Browser rendering and
live deployment still need their own checks. Dependencies here are development
tools; the hosted page uses the bundled presentation and existing assets.

See [the public release verification record](../../docs/PUBLIC_RELEASE_2026-12-06.md)
for the actual browser checks, runtime versions, deployment links and remaining
limits. Automated DOM and mocked Canvas2D checks supplement browser QA; they
are not mobile-device or real-provider tests.
