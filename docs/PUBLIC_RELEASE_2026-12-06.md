# MathScope v0.3.1 public workspace — 2026-12-06

This release makes the current MathScope research workspace publicly accessible
with English as the default language, a Korean option, CPU visualization, and an
optional user-selected cloud AI workflow. It preserves the scope of the existing
mathematical evidence. Public software availability does not certify the open
research obligations or change the final-field/M4 HOLD status.

## Public entry points

| Resource | Link |
| --- | --- |
| Current workspace, English | <https://project29770.websitepublisher.ai/?lang=en> |
| Current workspace, Korean | <https://project29770.websitepublisher.ai/?lang=ko> |
| Computation service API | <https://mathscope-compute.onrender.com/docs> |
| Optional, isolated AI workspace | <https://mathscope-compute.onrender.com/v1/ai/workspace> |
| Public source | <https://github.com/leegahuyn/MathScopeCompute> |
| Installation and reproduction | [REPRODUCIBILITY.md](REPRODUCIBILITY.md) |
| Small researcher examples | [examples/README.md](../examples/README.md) |
| Lean scope and verification | [FORMAL_VERIFICATION.md](FORMAL_VERIFICATION.md) |
| License and provenance | [LICENSING.md](LICENSING.md) |

The project root now serves the current `v0.3.1.html` page. The older
`v0.3.1-en.html` remains available for reopening/exporting its own sessions and
contains a link to the current bilingual workspace. The v0.2.1 page remains at
`index.html`; shared archived JavaScript assets are preserved.

## The opening choice

Every load first asks **Would you like to use AI?**

- **No — use MathScope myself** closes the dialog and opens manual use. It does
  not check AI capabilities, test a key, or call a model.
- **Yes — choose an API** opens a provider selector. The user chooses Anthropic
  or OpenAI, then opens the separate AI workspace. The link contains only the
  validated provider and language; it uses `noopener noreferrer`.
- The separate page asks for a model ID and the user's own provider key, shows
  the transmission/billing notice, and requires acknowledgement. Preparing
  settings does not make a provider call. Only an explicit **Send** does.
- **AI settings · optional** lets a manual user revisit the opening choice.

The WebsitePublisher IDE has no key, model, prompt, or chat-result field and no
AI request transport. It does not transfer a research session to the other page.
The isolated page and HTTPS gateway necessarily handle the supplied key when a
request is sent. This is an explicit trust boundary, not a claim that a website
can use a provider key without accessing it. Use a restricted, revocable key.
See [the complete optional AI contract](OPTIONAL_AI_GATEWAY.md).

## Where computation runs

| Work | Execution and limits |
| --- | --- |
| Editing, session controls and small reference calculations | Browser CPU; no AI account required |
| Core S³/S²/T² visualization | Canvas2D CPU projection of the existing finite display geometry; at most 2,400 sampled vertices and 10 FPS |
| P7/P8 and M2 CPU views | Existing Canvas2D/CPU paths selected by the public preference |
| Advanced Python adapters | Existing separate MathScopeCompute service when explicitly selected |
| Lean verification | Existing separate verification environment when requested |
| Optional AI | User-selected cloud provider, reached through the isolated page and stateless gateway |

The core CPU view does not construct a WebGL renderer when CPU mode is selected.
Some optional advanced 3D panels remain unavailable without WebGL, with their
numerical values, tables or independent 2D paths retained. The archived M1 AUTO
renderer can probe WebGL before using its existing CPU fallback. This release
does not promise that every historical 3D module has been rewritten for CPU or
that every research dependency works offline.

Stage 3 now starts in **BROWSER · reference** mode. Users can explicitly select
**CLOUD · MathScopeCompute** for the Python service. Neither path requires cloud
AI. JavaScript and Python were checked; this application change does not add or
certify a Java/JVM runtime.

## Language and source preservation

English is the initial preference on a fresh visit. `?lang=en` or `?lang=ko`
selects an explicit language, and the language control remembers its own
preference independently of research sessions. Returning users can retain their
chosen language.

The reviewed English catalog contains 2,682 entries. The locale layer translates
presentation text and safe human-facing attributes. It preserves source code,
editor and input values, raw JSON, user session identifiers, proof records and
machine statuses. Original research material can therefore remain in Korean
inside protected records. Export continues to serialize the original application
state rather than translated DOM text.

The publication comparison accounts for all 70 original script entries: 63 are
unchanged, six have scoped presentation changes, and the core asset reference is
replaced by the reviewed public CPU module. All 23 embedded data payloads remain
unchanged. The [integrity receipt](public-release-evidence/publication-integrity.json)
records the baseline, source hashes and permitted differences. The platform can
normalize JSON escapes and generated HTML wrappers; whole-page byte equality
with an offline reconstruction is not claimed.

## Verification performed

### Python and optional AI boundaries

The final local Python environment was **3.12.16**. The full backend suite passed
**222 tests** in 28.02 seconds; the focused gateway/workspace subset passed
**61 tests**. These figures overlap and should not be added together. One existing
Starlette/httpx deprecation warning remains.

Provider transport was mocked. Tests cover request/body/token/time limits,
sanitized errors, no owner-key fallback, no redirect or retry, fixed destinations,
strict workspace headers, safe static routing, and separation of the AI origin
policy from compute CORS. See the [local receipt](public-release-evidence/isolated-ai-local-tests.json).

The browser workspace has no automatic connection test. Mocked interaction tests
cover explicit consent, inert output, disconnect and page-exit clearing,
cancellation, stale success/error races, and no storage or cross-window bridge.
No real provider key or paid model completion was used in these checks.

The separate AI page was subsequently verified live at **09:02:05 KST** on
2026-12-06. Its HTML, JavaScript and CSS returned HTTP 200 and exactly matched
the checked source hashes. All **16 deployment checks** passed, including CSP
and the other security headers. Empty JSON from the Render origin returned a
sanitized 422; the public IDE origin returned 403. The check sent no key and made
no provider call. See [the deployment receipt](public-release-evidence/live-ai-deployment.json).

The gateway and isolation changes are recorded in [PR 33](https://github.com/leegahuyn/MathScopeCompute/pull/33)
and [PR 34](https://github.com/leegahuyn/MathScopeCompute/pull/34). The isolation
PR's [Python CI run](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47584794590)
and the [main-branch run](https://github.com/leegahuyn/MathScopeCompute/actions/runs/47585120609)
passed before this deployment check.

### JavaScript and browser checks

Using **Node.js 24.22.3**, `npm run check` and `npm test` passed. The suite includes
locale restoration and protected data, the credential-free provider handoff,
**17 CPU renderer checks** using actual pinned Three.js geometry/camera math,
and the isolated page's mocked interactions. Canvas calls in those functional
tests are mocked; their result is supplemented by live browser checks.

The public Chrome session verified:

- The English opening prompt, Korean equivalent, No/manual route, Yes/provider
  selection and fixed separate-workspace link.
- Foundation self-test PASS.
- Visible CPU sphere at `c=0.6`, with radius `0.8`; empty slice at `c=1.2`; one
  point at `c=1`. Camera and slider interactions were exercised. A subsequent
  fresh-entry check found and fixed an auto-height/canvas layout feedback loop
  that cleared the bitmap after painting. In published page version 155, the
  sphere appeared without camera or slider interaction and the host and bitmap
  remained at 542 by 535 pixels from draw 8 through draw 149. A regression model
  also reproduces the old drift as a negative control. This is scoped Chrome
  verification, not a timing guarantee across devices. See
  [the observations and diagnosis](public-release-evidence/cpu-browser-observations.json).
- Browser Poisson reference at N=16: completed, residual
  `1.6342482922482304e-13`, maximum grid error `0.002826502882343318`.
- Result and solver-provenance JSON were byte-identical across a Korean-to-English
  switch after that computation.
- An explicit live cloud Poisson run at N=16 completed through `poisson.fd.v1`,
  with residual `4.014566457044566e-13`, a fresh job ID and numerical evidence
  scope. This was a preview; no evidence was committed by the check.

The browser reported WebMCP as unsupported. Native WebMCP interoperability was
not simulated or claimed. Mobile-device raster, all historical modules and all
provider/model combinations were not tested.

### Live numerical service

Eighteen public HTTP checks passed, including health, 16 adapters, the frontend
CORS boundary, ODE accuracy, Poisson refinement and the service self-test. The
self-test reported **13/13** checks passing. ODE maximum sampled error was
`3.984945706747567e-11`. Poisson errors for the 7/15 grids were
`0.012950746721879014` and `0.003218964440079075`, giving observed order
`2.0083667395263802`.

The live service reported Python **3.14.3**, NumPy **2.5.5**, SciPy **1.18.1**,
mpmath **1.4.1**, GUDHI **3.13.0**, and Ripser **0.6.15**. That live environment is
distinct from the local Python 3.12 suite. The service's version string does not
expose its deployed Git commit. See [the HTTP receipt](public-release-evidence/live-numerical-checks.json).

## Reproduce the checks

```sh
# From the repository root, after installing the documented Python environment:
python -m pytest -q

# The public frontend checks and mocked isolated-AI interactions:
cd web/public-release
npm ci --ignore-scripts
npm run check
npm test
```

To check the deployed AI page without a key or a paid request:

```sh
python tools/verify_optional_ai_deployment.py --out /tmp/mathscope-ai-deployment.json
```

This last command compares the public static assets to the checkout, verifies
security headers, and sends only empty JSON for two expected validation failures.
It cannot verify an API account, model entitlement, billing setup or successful
model completion.

For publication reconstruction and integrity verification, use the commands in
[web/public-release/README.md](../web/public-release/README.md). Large historical
page snapshots are not duplicated into this repository.

## Hosting and research limits

The WebsitePublisher Free tier serves the public URL but forces `noindex,
nofollow`. Search-engine indexing is therefore not enabled. The project is at
its page capacity and exceeds its asset/integration allowance; no archived
pages were deleted and no paid plan was purchased. The generated public HTML
retains platform metadata normalization, including omission of the ordinary
description meta tag despite the stored page description; the CPU title and
English language attribute are emitted.

The Agent Ready scan is an automated discoverability/accessibility review, not
a proof that the application or every mathematical claim is correct. Its
pre-final-label snapshot found missing discovery files and legacy heading/table
issues; the two identified missing control labels were subsequently added.
The historical icon buttons retain descriptive accessible names rather than
being renamed to arrow glyphs solely to satisfy a scanner heuristic.

The recorded M3 56/64, 57/64 and later 62/64 statuses belong to different source
snapshots and are not interchangeable. OPEN obligations, M4 and final C/D field
HOLD conditions remain explicit. AI output is an **AI_DRAFT** and cannot promote
itself to formal or theorem-backed evidence. License scope remains governed by
the MIT grant and the separately licensed materials listed in
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
