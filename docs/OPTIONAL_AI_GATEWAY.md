# Optional AI assistance with a user-supplied key

MathScope's numerical IDE can be used without AI. The optional AI gateway is a
separate, stateless text-assistance route. It does not run mathematics adapters,
execute generated code, edit the research session, or issue evidence or proof
receipts. The existing Stage 5 local workflow suggestions remain a separate
rule-based feature.

The website's **Use AI?** choice must keep **No** entirely local: no AI
capabilities check, connection test, or model request. Choosing **Yes** lets the
user select Anthropic or OpenAI, enter an explicit model ID and their own API
key, and send an explicit prompt. A connection setting alone must not trigger a
paid request. Provider/model availability depends on that user's account.

## Data and credential handling

Before sending a request, the website explains that the user's key and prompt
pass through the MathScope HTTPS gateway to the selected provider. Keep the key
in transient browser memory only, clear it on disconnect, and never include it
in localStorage, sessionStorage, research sessions, exported files, URLs,
analytics, or console logs. Render the returned text as text, not executable
HTML.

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

`GET /v1/ai/capabilities` returns local gateway metadata and makes no provider
request. A frontend should request it only after the user selects AI mode.

`POST /v1/ai/chat` accepts only these fields:

| Field | Accepted value |
| --- | --- |
| `provider` | `anthropic` or `openai` |
| `model` | An explicit model ID, 1–128 ASCII characters; letters, numbers, `.`, `_`, `:`, `-` |
| `prompt` | A nonblank string, at most 8,000 characters |
| `api_key` | The user's provider key; never an owner key bundled in the website |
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

The new router is registered in `app/main.py`; the existing `httpx` dependency
is sufficient. No server-side provider secret is needed or used. Deployment of
the updated backend is required before a published frontend can use the new
routes. No credential or paid provider request is needed for the test suite.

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
Browser POST origins are checked against `MATHSCOPE_ALLOWED_ORIGINS`. As with the
existing service, CORS is not a replacement for credential handling.

## Verification

Run the focused tests without a real provider key:

```bash
python -m pytest tests/test_ai_gateway.py -q
```

Tests replace provider transport with an in-memory mock. They verify both wire
contracts, missing/invalid keys, schema and byte limits, non-allowlisted origins,
no owner-key fallback, sanitized errors, no redirect/retry, response limits,
deadline release, rate/concurrency limits, and the non-evidence response
boundary. Passing those tests does not demonstrate a live provider account,
model entitlement, billing setup, or real model completion.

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
