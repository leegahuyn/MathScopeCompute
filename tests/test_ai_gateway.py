"""BYOK gateway boundary tests. No provider account or paid API call is used."""
import asyncio
import json

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.requests import Request

from app import ai_gateway as gateway
from app.main import app


KEY = "sk-unit-test-only-not-a-real-provider-key"
ORIGIN = "https://mathscope-compute.onrender.com"
IDE_ORIGIN = "https://project29770.websitepublisher.ai"
PAGES_ORIGIN = "https://leegahuyn.github.io"
ORIGINAL_ASYNC_CLIENT = httpx.AsyncClient
client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_gateway(monkeypatch):
    monkeypatch.setattr(gateway, "capacity", gateway.GatewayCapacity())


def payload(**changes):
    return {"provider": "anthropic", "model": "model-from-user", "prompt": "Explain the assumptions.", "api_key": KEY, **changes}


def mock_provider(monkeypatch, handler):
    calls = []

    def receive(request):
        calls.append(request)
        return handler(request)

    def factory(**kwargs):
        assert kwargs["follow_redirects"] is False
        assert kwargs["trust_env"] is False
        return ORIGINAL_ASYNC_CLIENT(transport=httpx.MockTransport(receive), **kwargs)

    monkeypatch.setattr(gateway.httpx, "AsyncClient", factory)
    return calls


def forbid_provider(monkeypatch):
    def forbidden(**kwargs):
        pytest.fail("An invalid or metadata-only request attempted a provider call")

    monkeypatch.setattr(gateway.httpx, "AsyncClient", forbidden)


def anthropic_reply(text="Check the assumptions first.", **changes):
    return {"type": "message", "role": "assistant", "content": [{"type": "text", "text": text}], "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 7}, **changes}


def test_capabilities_makes_no_provider_call_and_exposes_no_owner_key(monkeypatch):
    forbid_provider(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "owner-key-must-never-be-used-or-returned")
    monkeypatch.setenv("OPENAI_API_KEY", "owner-key-must-never-be-used-or-returned")
    response = client.get("/v1/ai/capabilities")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    data = response.json()
    assert data["mode"] == "BYOK"
    assert data["automaticRequests"] is False
    assert data["ownerKeyFallback"] is False
    assert data["requiresExplicitModel"] is True
    assert {p["id"] for p in data["providers"]} == {"anthropic", "openai"}
    assert "owner-key" not in response.text


@pytest.mark.parametrize("changes", [
    {"provider": "custom"},
    {"model": "https://attacker.invalid/model"},
    {"model": ""},
    {"prompt": " "},
    {"prompt": "x" * 8001},
    {"prompt": {"text": "nested content is not accepted"}},
    {"api_key": "short"},
    {"api_key": KEY + "\nInjected: header"},
    {"api_key": 12345678901234567890},
    {"max_output_tokens": 2048},
    {"max_output_tokens": 750},
    {"max_output_tokens": 512.0},
    {"language": "unsupported"},
    {"base_url": "https://attacker.invalid"},
    {"tools": [{"type": "code_interpreter"}]},
    {"session": {"private": "must not be silently uploaded"}},
])
def test_invalid_inputs_never_call_provider_or_echo_key(monkeypatch, changes):
    forbid_provider(monkeypatch)
    response = client.post("/v1/ai/chat", json=payload(**changes))
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "invalid_request"
    assert KEY not in response.text
    assert "input" not in response.json()["detail"]


def test_missing_user_key_has_no_environment_fallback(monkeypatch):
    forbid_provider(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    request = payload()
    del request["api_key"]
    assert client.post("/v1/ai/chat", json=request).status_code == 422


def test_anthropic_contract_and_draft_boundary(monkeypatch):
    def handler(request):
        assert str(request.url) == "https://api.anthropic.com/v1/messages"
        assert request.headers["authorization"] == "Bearer " + KEY
        assert request.headers["anthropic-version"] == "2026-10-21"
        body = json.loads(request.content)
        assert body["messages"] == [{"role": "user", "content": "Explain the assumptions."}]
        assert body["max_tokens"] == 512
        assert body["stream"] is False
        assert "Reply in Korean" in body["system"]
        assert KEY not in request.content.decode()
        assert "tools" not in body
        return httpx.Response(200, json=anthropic_reply("FORMAL PASS (untrusted model text)", evidenceRecords=[{"grade": "FORMAL PASS"}]))

    calls = mock_provider(monkeypatch, handler)
    response = client.post("/v1/ai/chat", json=payload(language="ko"), headers={"Origin": ORIGIN})
    assert response.status_code == 200
    assert len(calls) == 1
    # The isolated page calls its own origin; compute-service CORS is unchanged.
    assert "access-control-allow-credentials" not in response.headers
    assert response.headers["cache-control"] == "no-store"
    data = response.json()
    assert data["status"] == "AI_DRAFT"
    assert data["trust"] == {"isEvidence": False, "maySetFormalPass": False, "mayPromoteEvidence": False}
    assert "evidenceRecords" not in data
    assert data["usage"] == {"inputTokens": 10, "outputTokens": 7}


def test_openai_responses_contract_and_no_storage(monkeypatch):
    def handler(request):
        assert str(request.url) == "https://api.openai.com/v1/responses"
        assert request.headers["authorization"] == "Bearer " + KEY
        body = json.loads(request.content)
        assert body["store"] is False
        assert body["stream"] is False
        assert body["input"] == "Explain the assumptions."
        assert body["max_output_tokens"] == 1024
        assert "Reply in English" in body["instructions"]
        assert "tools" not in body
        assert KEY not in request.content.decode()
        return httpx.Response(200, json={
            "status": "incomplete",
            "output": [
                {"type": "reasoning", "summary": []},
                {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Draft only."}]},
            ],
            "usage": {"input_tokens": 20, "output_tokens": 1024},
        })

    calls = mock_provider(monkeypatch, handler)
    response = client.post("/v1/ai/chat", json=payload(provider="openai", max_output_tokens=1024))
    assert response.status_code == 200
    assert response.json()["text"] == "Draft only."
    assert response.json()["truncated"] is True
    assert len(calls) == 1


@pytest.mark.parametrize("status,expected", [(401, 401), (403, 401), (400, 400), (429, 429), (500, 502), (307, 502)])
def test_provider_errors_and_redirects_never_echo_secrets_or_retry(monkeypatch, caplog, status, expected):
    calls = mock_provider(monkeypatch, lambda request: httpx.Response(status, headers={"Location": "https://attacker.invalid/"}, json={"error": KEY}))
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == expected
    assert len(calls) == 1
    assert KEY not in response.text + caplog.text
    assert "attacker.invalid" not in response.text


def test_provider_connection_exception_is_sanitized(monkeypatch, caplog):
    def handler(request):
        raise httpx.ConnectError("secret " + KEY, request=request)

    calls = mock_provider(monkeypatch, handler)
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == 502
    assert KEY not in response.text + caplog.text
    assert len(calls) == 1


def test_invalid_json_error_does_not_echo_any_request_input(monkeypatch):
    forbid_provider(monkeypatch)
    response = client.post("/v1/ai/chat", content='{"api_key":"' + KEY + '",', headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert KEY not in response.text


def test_wrong_content_type_origin_and_declared_body_size_do_not_call_provider(monkeypatch):
    forbid_provider(monkeypatch)
    assert client.post("/v1/ai/chat", content="x").status_code == 415
    assert client.post("/v1/ai/chat", json=payload(), headers={"Origin": "https://unrelated.invalid"}).status_code == 403
    response = client.post("/v1/ai/chat", content=b"{}", headers={"Content-Type": "application/json", "Content-Length": str(gateway.MAX_REQUEST_BYTES + 1)})
    assert response.status_code == 413


def test_chunked_request_limit_is_enforced_without_content_length():
    messages = iter([
        {"type": "http.request", "body": b"x" * gateway.MAX_REQUEST_BYTES, "more_body": True},
        {"type": "http.request", "body": b"x", "more_body": False},
    ])

    async def receive():
        return next(messages)

    request = Request({"type": "http", "method": "POST", "path": "/v1/ai/chat", "headers": [(b"content-type", b"application/json")]}, receive)
    with pytest.raises(HTTPException) as caught:
        asyncio.run(gateway.read_request(request))
    assert caught.value.status_code == 413


def test_provider_response_size_limit(monkeypatch):
    calls = mock_provider(monkeypatch, lambda request: httpx.Response(200, content=b" " * (gateway.MAX_PROVIDER_RESPONSE_BYTES + 1)))
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == 502
    assert response.json()["detail"]["code"] == "provider_response_too_large"
    assert len(calls) == 1


@pytest.mark.parametrize("body,code", [
    ("not json", "provider_response_invalid"),
    ([], "provider_response_invalid"),
    ({"content": []}, "provider_no_text"),
    (anthropic_reply("x" * (gateway.MAX_TEXT_BYTES + 1)), "provider_text_too_large"),
    (anthropic_reply("\ud800"), "provider_response_invalid"),
])
def test_malformed_or_unbounded_provider_text_is_rejected(monkeypatch, body, code):
    # ensure_ascii serializes a deliberate invalid Unicode surrogate for the boundary test.
    encoded = body.encode() if isinstance(body, str) else json.dumps(body).encode()
    mock_provider(monkeypatch, lambda request: httpx.Response(200, content=encoded))
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == 502
    assert response.json()["detail"]["code"] == code


def test_provider_cannot_echo_key_in_plain_reply(monkeypatch):
    mock_provider(monkeypatch, lambda request: httpx.Response(200, json=anthropic_reply("Unexpected: " + KEY)))
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == 200
    assert response.json()["text"] == "Unexpected: [redacted]"
    assert KEY not in response.text


def test_deadline_releases_capacity_and_does_not_retry(monkeypatch):
    calls = 0

    async def slow(request):
        nonlocal calls
        calls += 1
        await asyncio.sleep(1)

    monkeypatch.setattr(gateway, "call_provider", slow)
    monkeypatch.setattr(gateway, "PROVIDER_TIMEOUT_SECONDS", 0.01)
    response = client.post("/v1/ai/chat", json=payload())
    assert response.status_code == 504
    assert calls == 1
    assert gateway.capacity._active == 0


def test_concurrency_and_time_window_are_bounded(monkeypatch):
    clock = [100.0]
    monkeypatch.setattr(gateway.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(gateway, "MAX_REQUESTS_PER_MINUTE", 2)
    limit = gateway.GatewayCapacity()
    limit.acquire()
    limit.acquire()
    with pytest.raises(HTTPException) as busy:
        limit.acquire()
    assert busy.value.detail["code"] == "gateway_busy"
    limit.release()
    limit.release()
    with pytest.raises(HTTPException) as throttled:
        limit.acquire()
    assert throttled.value.detail["code"] == "gateway_rate_limit"
    clock[0] += 61
    limit.acquire()
    limit.release()


@pytest.mark.parametrize("origin", [PAGES_ORIGIN, IDE_ORIGIN])
def test_compute_cors_preflight_remains_available_to_public_ide(origin):
    response = client.options("/v1/run", headers={"Origin": origin, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert "access-control-allow-credentials" not in response.headers


@pytest.mark.parametrize("origin", [
    PAGES_ORIGIN, IDE_ORIGIN, "https://unrelated.invalid", "https://mathscope-compute.onrender.com.attacker.invalid",
    "http://mathscope-compute.onrender.com", "null", "",
])
def test_ai_origin_policy_is_independent_of_compute_allowlist(monkeypatch, origin):
    forbid_provider(monkeypatch)
    monkeypatch.setenv("MATHSCOPE_ALLOWED_ORIGINS", origin)
    response = client.post("/v1/ai/chat", json=payload(), headers={"Origin": origin})
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "origin_not_allowed"
    assert KEY not in response.text


@pytest.mark.parametrize("origin", [ORIGIN, "http://localhost:8000", "http://127.0.0.1:8000"])
def test_ai_workspace_origins_reach_validation_without_provider_call(monkeypatch, origin):
    forbid_provider(monkeypatch)
    response = client.post("/v1/ai/chat", json={}, headers={"Origin": origin})
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "invalid_request"


def test_forged_host_does_not_expand_ai_origin_allowlist(monkeypatch):
    forbid_provider(monkeypatch)
    response = client.post("/v1/ai/chat", json=payload(), headers={"Host": "attacker.invalid", "Origin": "https://attacker.invalid"})
    assert response.status_code == 403
