# Optional AI assistance with a user-supplied key

MathScope's numerical IDE can be used without AI. The optional AI gateway is a
separate, stateless text-assistance route. It does not run mathematics adapters,
execute generated code, edit the research session, or issue evidence or proof
receipts. The existing Stage 5 local workflow suggestions remain a separate
rule-based feature.

The website's **Use AI?** choice keeps **No** entirely local: no AI
capabilities check, connection test, or model request. Choosing **Yes** lets the
user select Anthropic or OpenAI and open a separate AI workspace. Entering a key
and choosing connection settings there still makes no provider request. Only
the workspace's explicit **Send to selected API** action sends a prompt.
Provider/model availability depends on that user's account.

## Separate browser surfaces

The research IDE and the credential-entry page use different origins:

| Surface | Responsibility |
| --- | --- |
| `https://leegahuyn.github.io/MathScopeCompute/` | The public research IDE and provider/language selection; no AI key or prompt fields and no AI chat request |
| `https://project29770.websitepublisher.ai/` | The retained legacy IDE during migration, with the same credential-free AI handoff |
| `https://mathscope-compute.onrender.com/v1/ai/workspace` | A small standalone page for the user's provider, explicit model ID, API key, consent, prompt, and unverified answer |

The IDE opens a fixed Render workspace URL in a new tab with
`rel="noopener noreferrer"`. Only the selected `provider` and `lang` are included
in that URL. The main IDE does not receive the key, prompt, or conversation. The
workspace does not receive research sessions, evidence, source files, or other
IDE state. Neither page uses `postMessage` or an opener connection to exchange
that data. Users can deliberately type or paste the text they want to submit in
the workspace.

The workspace loads only its own `workspace.js` and `workspace.css` from
`/v1/ai/assets/`. It does not load the large research IDE, external scripts,
fonts, analytics, or other CDN assets. HTML and asset responses have a restrictive
Content Security Policy: scripts, styles, and connections are limited to the
same origin; default resource loading, framing, native form submission, workers,
and object embedding are blocked. The responses also set
`Cross-Origin-Opener-Policy: same-origin`,
`Cross-Origin-Resource-Policy: same-origin`, `Referrer-Policy: no-referrer`,
`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, and
`Cache-Control: no-store`. This is separation from the IDE, not a claim that the
browser's `crossOriginIsolated` capability is enabled.

## Data and credential handling

Before configuration, the workspace explains that the user's key and prompt
pass through the MathScope HTTPS gateway on the workspace's own origin to the
selected provider. The user must acknowledge this transmission and the provider's
API charges. **Use these settings** performs local validation only; it does not
test credentials or call a model.

The key is held in a private page closure after configuration, and the password
field is cleared. The application does not put it in localStorage,
sessionStorage, cookies, research sessions, exported files, URLs, analytics, or
console logs. **Disconnect and clear** and the page's `pagehide` handler remove
the active connection reference and clear the key field, prompt, and answer.
This is an application-level memory lifecycle, not a guarantee of immediate
memory zeroization. The page script and gateway can access a key while handling
it; users must trust both. Use a dedicated key restricted to the required API
permissions and workspace/project, and revoke it when no longer needed.

The workspace sends a fixed same-origin `POST /v1/ai/chat` with cookies omitted.
It renders the answer as plain text. It does not execute generated code or
insert provider output as HTML. Disconnecting or stopping a wait invalidates
the active request so a late answer cannot restore cleared content. **Stop
waiting** aborts the browser's wait; a provider may already have received and
billed the request, and cancellation does not guarantee cancellation upstream.

The gateway uses only `api_key` supplied on that request. It does not read
`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or any owner credential from the server
environment. It does not persist or log request bodies, keys, prompts, model
answers, or provider error bodies. Hosting operators must also keep request-body
capture and tracing disabled for this route; the application cannot control
logging added by an external reverse proxy or observability service.

Only the explicit prompt is sent. MathScope does not automatically attach a
research session, source archive, evidence record, conversation history, or
uploaded file. Provider data-handling policies still apply. OpenAI requests set
`store:false`; that setting is not a blanket claim of zero provider retention.
For Anthropic, use a key scoped to the workspace you intend to use; this minimal
gateway does not accept a workspace-selection header.

## API

`GET /v1/ai/workspace` serves the isolated page. Its optional `provider` and `lang`
query parameters select known UI values only; they are not interpolated into
server-rendered HTML. The client keeps only those two parameters in its address.
`GET /v1/ai/assets/{asset_name}` serves only `workspace.js` or `workspace.css`.

`GET /v1/ai/capabilities` returns local gateway metadata and makes no provider
request. The IDE and workspace do not need to call it on startup or when
configuring a connection.

`POST /v1/ai/chat` accepts only these fields:

| Field | Accepted value |
| --- | --- |
| `provider` | `anthropic` or `openai` |
| `model` | An explicit model ID, 1–128 ASCII characters; starts with a letter or number, followed by letters, numbers, `.`, `_`, `:`, `-` |
| `prompt` | A nonblank string, at most 8,000 characters |
| `api_key` | The user's provider key, 20–512 printable ASCII characters without whitespace; never an owner key bundled in the website |
| `language` | Optional `en` or `ko`; default `en` |
| `max_output_tokens` | Optional `512` or `1024`; default `512` |

Unknown fields are rejected. There is no arbitrary endpoint, system prompt,
tool, file, or session parameter. Each call is independent; prior conversation
is not stored or automatically replayed.

A successful response has this shape:

```json
{
  "schema": "MathScope.AIChat/1",
  "status": "AI_DRAFT",
  "provider": "anthropic",
  "model": "the-model-selected-by-the-user",
  "text": "Unverified assistance text.",
  "usage": {"inputTokens": 100, "outputTokens": 50},
  "truncated": false,
  "trust": {
    "isEvidence": false,
    "maySetFormalPass": false,
    "mayPromoteEvidence": false
  }
}
```

Usage counts are the provider's reported counts, or `null` if unavailable. A
`truncated:true` response stopped at a provider limit or incomplete status; it
must not be presented as a complete answer. In the OpenAI Responses API,
`max_output_tokens` includes reasoning tokens as well as visible output. Some
models can exhaust a small budget without returning visible text; the gateway
then returns a bounded `provider_no_text` error and does not retry.

Errors have `{"detail":{"code":"...","message":"..."}}`. The gateway
sanitizes validation and provider errors rather than returning request input,
provider headers, raw provider error bodies, or exception text. Responses use
`Cache-Control: no-store`.

## Limits and deployment

The router is registered in `app/main.py`; the existing `httpx` dependency is
sufficient. No server-side provider secret is needed or used. Deploy the backend
and all three files in `app/ai_web/` before making the public AI link available.
The code and local tests do not establish that a live deployment has finished.
No credential or paid provider request is needed for the test suite or the
deployment checks below.

| Boundary | Limit |
| --- | --- |
| Request body | 32 KiB, checked while reading, before JSON parsing |
| Request-body deadline | 5 seconds |
| Concurrent provider calls | 2 per web process |
| Admitted provider requests | 20 per minute per web process |
| Provider deadline | 30 seconds overall, with shorter connection/write timeouts |
| Provider response | 128 KiB |
| Returned text | 32 KiB |
| Redirects and retries | Disabled; no automatic retry |
| Allowed destinations | Anthropic Messages and OpenAI Responses HTTPS URLs only |

The concurrency/rate admission counter stores only monotonic timestamps and an
active count. It resets when the process restarts and is not a durable account
quota. Provider usage is charged under the caller's provider account and limits.

Browser POSTs use a separate, explicit `AI_BROWSER_ORIGINS` allowlist:

- `https://mathscope-compute.onrender.com`
- `http://localhost:8000` for local development
- `http://127.0.0.1:8000` for local development

Any present `Origin` outside that list, including the GitHub Pages and
WebsitePublisher IDE origins, is rejected with HTTP 403 before its request
body is read. The workspace client always calls its own origin. The allowlist
is not derived from `Host`,
the request URL, or the compute service's `MATHSCOPE_ALLOWED_ORIGINS` setting.
General compute CORS behavior remains separate: the exact GitHub Pages origin
is allowed for numerical computations but is not added to `AI_BROWSER_ORIGINS`.
Requests without an `Origin` header remain available to non-browser clients
such as a CLI. Origin filtering
is a browser boundary, not authentication for arbitrary HTTP clients; every
provider request still requires the caller's own valid key.

## Verification

Run the focused tests without a real provider key. The Node interaction checks
use the release tooling's `linkedom` development dependency:

```bash
python -m pytest tests/test_ai_gateway.py -q
npm ci --prefix web/public-release
node tests/ai_workspace.cjs
```

Tests replace provider transport with an in-memory mock. They verify both wire
contracts, missing/invalid keys, schema and byte limits, non-allowlisted origins,
no owner-key fallback, sanitized errors, no redirect/retry, response limits,
deadline release, rate/concurrency limits, and the non-evidence response
boundary. Workspace checks cover the response security headers, exact asset
allowlist, query noninterpolation, rejection of IDE-origin AI requests,
credential fields without native form names, explicit consent and Send,
English/Korean selection, no startup/configuration fetch, inert answer rendering,
and stale-response/cancel/disconnect/pagehide behavior.

Before enabling the public link, verify the deployed workspace HTML and both
assets return HTTP 200 with the expected security headers. A safe check can send
an empty JSON object to `/v1/ai/chat`: with the Render `Origin` it should return a
sanitized HTTP 422 validation error; with either the GitHub Pages or
WebsitePublisher `Origin` it should return HTTP 403. These requests need no key
and must not reach a provider.

The tests use mocked provider transport; no real-key provider call was made for
this implementation's verification. Passing them does not demonstrate live
provider account access, model entitlement, billing setup, or real model
completion. Record deployment observations separately from test results.

## Provider references

The integration was checked against the official references on 2026-12-06:

- [Anthropic Messages API](https://platform.claude.com/docs/en/api/messages/create):
  `POST https://api.anthropic.com/v1/messages`, explicit `model`, `messages`,
  `max_tokens`, and top-level `system`. This integration pins
  `anthropic-version: 2026-10-21` and omits sampling parameters and tools.
- [Anthropic developer API keys](https://platform.claude.com/docs/en/manage-claude/api-keys):
  direct HTTP bearer authentication and workspace-scoped key behavior. The
  gateway sends exactly one authentication mechanism.
- [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create):
  `POST https://api.openai.com/v1/responses`, explicit `model`, text `input`,
  `instructions`, and `max_output_tokens`; returned text is read from the typed
  `output` array.
- [OpenAI Responses migration guide](https://developers.openai.com/api/docs/guides/migrate-to-responses):
  disabling response storage with `store:false`.
- [OpenAI API key safety](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety):
  recommends server-side credential handling, keeping keys secret, and suitable
  key restrictions. MathScope bundles no provider key; a user choosing this
  third-party workspace still enters their own key in a browser and entrusts it
  to the page script and gateway. Separating the page from the IDE does not
  eliminate that trust requirement.
- [Anthropic API key safety](https://support.claude.com/en/articles/9767949-api-key-best-practices-keep-your-keys-safe-and-secure):
  use separate keys, consider the trust required by third-party tools, and revoke
  keys that are no longer needed.
