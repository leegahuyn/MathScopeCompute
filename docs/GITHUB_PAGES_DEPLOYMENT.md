# MathScope v0.3.1 on GitHub Pages

The public frontend is built from the committed WebsitePublisher export in
`web/site-source`. English is the default; Korean is available through the
language setting. The intended project URL is
`https://leegahuyn.github.io/MathScopeCompute/`.

The frontend build does not download WebsitePublisher pages or assets. CI uses
Node.js 24 and installs locked npm dependencies to validate JavaScript and data
hydration; the Python site build itself uses only the local snapshot and the
standard library. Python,
Java, Lean, and optional cloud AI services continue to use their existing local
or backend execution environments; GitHub Pages serves static files.

## One-time snapshot import

`web/site-source/export-manifest.json` records 5 pages and 51 public assets from
WebsitePublisher project 29770. Each entry has an exact byte size and SHA-256.
Fourteen fragment assets are reconstructed from verified byte ranges of the
public v0.3.1 HTML, matching the independently exported fragment hashes.

The temporary `import-websitepublisher.yml` workflow runs only in
`leegahuyn/MathScopeCompute` on `migration/mathscope-pages-v031`. It downloads
only the known HTTPS project/CDN locations, validates redirects and all file
hashes, then commits only the snapshot files and completion marker to that same
branch with the job's scoped `GITHUB_TOKEN`. It does not execute downloaded
HTML, scripts, package files, or commands. It needs no external credentials.

The importer stops on changed source bytes, unsafe paths, unexpected hosts,
private assets, or a mismatched completion marker. A completed rerun verifies
the source locally without downloading it again. The push is never forced.
Remove the temporary import workflow after the source commit is reviewed and
before merging the migration branch.

For an already exported local copy, use Python 3.10 or newer:

```sh
python3 tools/import_websitepublisher.py \
  --manifest web/site-source/export-manifest.json \
  --from-directory /path/to/websitepublisher-export \
  --output web/site-source
python3 tools/import_websitepublisher.py --verify-only
```

The local directory must contain the manifest's `pages/` and `assets/` paths.
Fragment bytes can be reconstructed from the main page. The importer leaves the
audited manifest unchanged and writes `import-complete.json` only after all
files pass verification. Treat the raw snapshot as immutable; make deployment
adaptations in the builder instead of changing its locked bytes.

## Explore rendering on Pages

The builder applies `web/pages/explore-cpu.js` to the current English and Korean
workspace. It checks the original renderer hash, records the replacements in
the build manifest, and includes the resulting module hash in its filename.
S³ keeps its point sampler. The other eight Explore views project the existing
Three.js scene onto Canvas 2D when CPU is selected or WebGL 2 cannot start.
Depth and transparency are approximate. Computation and exports are unchanged.

The JavaScript check below runs `web/pages/tests/explore-cpu.mjs` against the
generated module. For a visual check, select CPU and open Functional Analysis,
Identifiability, Dynamics, Algebra and Perfectoid. Rotate, zoom, change a
parameter and reopen a view. Check sample selection again after reopening.

## Build and deploy

```sh
python3 tools/import_websitepublisher.py --verify-only
python3 tools/build_github_pages.py --output _site
python3 tools/check_github_pages.py _site
npm ci --ignore-scripts --prefix web/public-release
node tools/check_pages_javascript.mjs _site
```

For a browser preview, serve `_site` at `/MathScopeCompute/` on a local HTTP
server so the preview matches the production project base path.

1. Enable Pages once in repository **Settings → Pages → Build and deployment →
   Source: GitHub Actions**. The standard workflow token cannot bootstrap Pages
   administration; no extra token should be committed to do so.
2. Merge the reviewed source and build changes into `main`. Relevant pushes
   trigger `.github/workflows/pages.yml`; it can also be run manually on `main`.
3. Check the build, site checks, and `github-pages` deployment result. Visit the
   deployment's actual URL anonymously before announcing the migration.

Pull requests build and check the site without deploying. Production deployment
uses `contents: read` for checkout and only `pages: write` plus `id-token: write`
in its deployment job. The official actions are pinned to verified commit SHAs.
The deployed artifact contains `_site` only, not the whole research repository.

The project base path is `/MathScopeCompute/`; root-relative asset URLs need this
prefix. Pages supports a published site up to 1 GB, and deployment has a
10-minute timeout. Keep the former public site available until the Pages URL,
downloads, English/Korean selection, and backend integrations have been checked.

## Search visibility

The generated pages should have their new canonical URLs and reciprocal English
and Korean `hreflang` links, a public sitemap, and no inherited `noindex` policy.
Googlebot currently reads the first 2 MB of uncompressed HTML and most other
resources, so keep large embedded data outside the HTML and retain meaningful
visible content in the small entry pages.

Some preserved research JavaScript and data resources exceed that per-resource
limit. The static entry content and metadata remain crawlable, but complete
execution of every research module by Google's renderer is not claimed.

`https://leegahuyn.github.io/robots.txt` controls crawling for this host. A file
under `/MathScopeCompute/robots.txt` does not. The project sitemap can be hosted
under `/MathScopeCompute/sitemap.xml`. Public access and crawlable metadata are
prerequisites; actual indexing remains a search-engine decision.

## References

- [Configuring the Pages source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- [Googlebot resource limits](https://developers.google.com/search/docs/crawling-indexing/googlebot)
- [Localized URLs](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Robots file placement](https://developers.google.com/crawling/docs/robots-txt/create-robots-txt)
