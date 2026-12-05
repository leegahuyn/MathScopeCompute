"""Optional, stateless AI assistance using only the caller's provider key.

This router never reads an owner API key, executes generated code, or creates
mathematical evidence. Provider credentials and prompts are request-scoped;
neither request bodies nor provider error bodies are logged or persisted here.
"""
from __future__ import annotations

import asyncio
import json
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Literal

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator
from starlette.requests import ClientDisconnect
from starlette.responses import FileResponse


router = APIRouter(prefix="/v1/ai", tags=["Optional AI assistance"])

MAX_REQUEST_BYTES = 32 * 1024
MAX_PROMPT_CHARS = 8000
MAX_PROVIDER_RESPONSE_BYTES = 128 * 1024
MAX_TEXT_BYTES = 32 * 1024
MAX_CONCURRENT = 2
MAX_REQUESTS_PER_MINUTE = 20
BODY_TIMEOUT_SECONDS = 5.0
PROVIDER_TIMEOUT_SECONDS = 30.0
ANTHROPIC_VERSION = "2026-10-21"
PROVIDER_URLS = {
    "anthropic": "https://api.anthropic.com/v1/messages",
    "openai": "https://api.openai.com/v1/responses",
}
MODEL_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
NO_STORE = {"Cache-Control": "no-store", "Pragma": "no-cache"}
AI_BROWSER_ORIGINS = frozenset({
    "https://mathscope-compute.onrender.com",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
})
WORKSPACE_DIRECTORY = Path(__file__).resolve().parent / "ai_web"
WORKSPACE_HEADERS = {
    **NO_STORE,
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
        "img-src 'none'; font-src 'none'; object-src 'none'; worker-src 'none'; "
        "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}
SYSTEM_INSTRUCTIONS = (
    "You are an optional mathematical research assistant in MathScope. "
    "Provide suggestions as unverified drafts. State assumptions and uncertainty. "
    "Do not claim that a computation, proof, Lean kernel, or external tool was run. "
    "You cannot set FORMAL PASS, THEOREM-BACKED, PROVED, or evidence status, "
    "modify the user's research session, or execute code. "
    "Answer the user's explicit prompt only."
)


def fail(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code, "message": message}, headers=NO_STORE)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    provider: Literal["anthropic", "openai"]
    model: str = Field(min_length=1, max_length=128, pattern=MODEL_PATTERN)
    prompt: str = Field(min_length=1, max_length=MAX_PROMPT_CHARS)
    api_key: SecretStr = Field(min_length=20, max_length=512, repr=False)
    language: Literal["en", "ko"] = "en"
    max_output_tokens: int = Field(default=512, ge=512, le=1024)

    @field_validator("prompt")
    @classmethod
    def nonblank_prompt(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("A nonblank prompt is required")
        return value

    @field_validator("api_key")
    @classmethod
    def header_safe_key(cls, value: SecretStr) -> SecretStr:
        if any(ord(char) < 33 or ord(char) > 126 for char in value.get_secret_value()):
            raise ValueError("The key must be a printable ASCII token without whitespace")
        return value

    @field_validator("max_output_tokens")
    @classmethod
    def bounded_budget(cls, value: int) -> int:
        if value not in (512, 1024):
            raise ValueError("Choose 512 or 1024 output tokens")
        return value


class GatewayCapacity:
    """Small per-process admission limit; stores no IPs, keys, or prompts."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._starts: deque[float] = deque()
        self._active = 0

    def acquire(self) -> None:
        with self._lock:
            now = time.monotonic()
            while self._starts and self._starts[0] <= now - 60:
                self._starts.popleft()
            if self._active >= MAX_CONCURRENT:
                raise fail(429, "gateway_busy", "The AI gateway is busy. Try again later.")
            if len(self._starts) >= MAX_REQUESTS_PER_MINUTE:
                raise fail(429, "gateway_rate_limit", "The AI gateway request limit was reached. Try again later.")
            self._active += 1
            self._starts.append(now)

    def release(self) -> None:
        with self._lock:
            self._active -= 1


capacity = GatewayCapacity()


@router.get("/workspace", include_in_schema=False)
def workspace() -> FileResponse:
    # A static document: no query value or credential is interpolated into HTML.
    # Its own script recognizes only allowlisted provider/lang query values.
    return FileResponse(WORKSPACE_DIRECTORY / "workspace.html", media_type="text/html", headers=WORKSPACE_HEADERS)


@router.get("/assets/{asset_name}", include_in_schema=False)
def workspace_asset(asset_name: str) -> FileResponse:
    assets = {"workspace.js": "text/javascript", "workspace.css": "text/css"}
    if asset_name not in assets:
        raise fail(404, "asset_not_found", "The workspace asset does not exist.")
    return FileResponse(WORKSPACE_DIRECTORY / asset_name, media_type=assets[asset_name], headers=WORKSPACE_HEADERS)


@router.get("/capabilities")
def capabilities(response: Response) -> dict[str, Any]:
    response.headers.update(NO_STORE)
    return {
        "schema": "MathScope.AICapabilities/1",
        "mode": "BYOK",
        "providers": [
            {"id": "anthropic", "name": "Anthropic / Claude", "api": "Messages"},
            {"id": "openai", "name": "OpenAI", "api": "Responses"},
        ],
        "chatEndpoint": "/v1/ai/chat",
        "workspaceEndpoint": "/v1/ai/workspace",
        "browserCredentialSurface": "isolated same-origin workspace only",
        "requiresUserApiKey": True,
        "requiresExplicitModel": True,
        "automaticRequests": False,
        "ownerKeyFallback": False,
        "serverStoresKeys": False,
        "serverStoresPrompts": False,
        "fullSessionUpload": False,
        "limits": {
            "maxRequestBytes": MAX_REQUEST_BYTES,
            "maxPromptCharacters": MAX_PROMPT_CHARS,
            "outputTokenChoices": [512, 1024],
            "defaultOutputTokens": 512,
            "maxConcurrentPerProcess": MAX_CONCURRENT,
            "maxRequestsPerMinutePerProcess": MAX_REQUESTS_PER_MINUTE,
            "providerTimeoutSeconds": PROVIDER_TIMEOUT_SECONDS,
        },
        "trust": {"isEvidence": False, "maySetFormalPass": False, "mayPromoteEvidence": False},
        "privacy": "The supplied key and prompt pass through this HTTPS gateway to the selected provider. Provider data-handling policies apply.",
    }


async def read_request(request: Request) -> ChatRequest:
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise fail(415, "json_required", "Send an application/json request.")
    origin = request.headers.get("origin")
    if origin is not None and origin not in AI_BROWSER_ORIGINS:
        raise fail(403, "origin_not_allowed", "Use the isolated AI workspace for browser requests.")
    try:
        length = int(request.headers.get("content-length", "0"))
    except ValueError:
        raise fail(400, "invalid_length", "Invalid request length.") from None
    if length < 0:
        raise fail(400, "invalid_length", "Invalid request length.")
    if length > MAX_REQUEST_BYTES:
        raise fail(413, "request_too_large", "The AI request exceeds 32 KiB.")
    body = bytearray()
    try:
        async with asyncio.timeout(BODY_TIMEOUT_SECONDS):
            async for chunk in request.stream():
                if len(body) + len(chunk) > MAX_REQUEST_BYTES:
                    raise fail(413, "request_too_large", "The AI request exceeds 32 KiB.")
                body.extend(chunk)
    except TimeoutError:
        raise fail(408, "request_timeout", "The AI request body took too long to arrive.") from None
    except ClientDisconnect:
        raise fail(400, "request_disconnected", "The AI request was disconnected.") from None
    try:
        return ChatRequest.model_validate_json(body)
    except (ValidationError, ValueError, TypeError):
        # Pydantic's usual error details include raw input; never expose a key.
        raise fail(422, "invalid_request", "Provide a supported provider, an explicit model, a nonblank prompt of at most 8000 characters, a valid API key, and an output budget of 512 or 1024.") from None
    finally:
        body.clear()


def provider_request(request: ChatRequest) -> tuple[str, dict[str, str], dict[str, Any]]:
    instructions = SYSTEM_INSTRUCTIONS + (" Reply in Korean." if request.language == "ko" else " Reply in English.")
    headers = {
        "Authorization": "Bearer " + request.api_key.get_secret_value(),
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if request.provider == "anthropic":
        headers["anthropic-version"] = ANTHROPIC_VERSION
        payload = {
            "model": request.model,
            "max_tokens": request.max_output_tokens,
            "system": instructions,
            "messages": [{"role": "user", "content": request.prompt}],
            "stream": False,
        }
    else:
        payload = {
            "model": request.model,
            "max_output_tokens": request.max_output_tokens,
            "instructions": instructions,
            "input": request.prompt,
            "store": False,
            "stream": False,
        }
    return PROVIDER_URLS[request.provider], headers, payload


def provider_error(status: int) -> HTTPException:
    if status in (401, 403):
        return fail(401, "provider_authentication_failed", "The provider rejected this API key or its permissions.")
    if status == 429:
        return fail(429, "provider_rate_limit", "The provider rate or usage limit was reached. Check your provider account.")
    if 400 <= status < 500:
        return fail(400, "provider_request_rejected", "The provider rejected the model or request. Check your model ID and account access.")
    return fail(502, "provider_unavailable", "The provider could not complete this request.")


async def call_provider(request: ChatRequest) -> dict[str, Any]:
    url, headers, payload = provider_request(request)
    timeout = httpx.Timeout(25.0, connect=5.0, write=5.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False, trust_env=False) as client:
        async with client.stream("POST", url, headers=headers, json=payload) as response:
            if response.status_code != 200:
                # Do not include or log the provider's body, headers, or exception.
                raise provider_error(response.status_code)
            raw = bytearray()
            async for chunk in response.aiter_bytes(chunk_size=8192):
                if len(raw) + len(chunk) > MAX_PROVIDER_RESPONSE_BYTES:
                    raise fail(502, "provider_response_too_large", "The provider response exceeded the gateway limit.")
                raw.extend(chunk)
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        raise fail(502, "provider_response_invalid", "The provider returned an invalid response.") from None
    if not isinstance(data, dict):
        raise fail(502, "provider_response_invalid", "The provider returned an invalid response.")
    return data


def plain_reply(request: ChatRequest, data: dict[str, Any]) -> dict[str, Any]:
    pieces = []
    if request.provider == "anthropic":
        content = data.get("content")
        if isinstance(content, list):
            pieces = [item["text"] for item in content if isinstance(item, dict) and item.get("type") == "text" and isinstance(item.get("text"), str)]
        truncated = data.get("stop_reason") == "max_tokens"
    else:
        output = data.get("output")
        for message in output if isinstance(output, list) else []:
            if not isinstance(message, dict) or message.get("type") != "message" or message.get("role") != "assistant":
                continue
            for item in message.get("content", []) if isinstance(message.get("content"), list) else []:
                if isinstance(item, dict) and item.get("type") == "output_text" and isinstance(item.get("text"), str):
                    pieces.append(item["text"])
                elif isinstance(item, dict) and item.get("type") == "refusal" and isinstance(item.get("refusal"), str):
                    pieces.append(item["refusal"])
        truncated = data.get("status") == "incomplete"
    text = "\n".join(pieces).replace(request.api_key.get_secret_value(), "[redacted]")
    if not text.strip():
        raise fail(502, "provider_no_text", "The provider returned no text within this token budget. Check your model and output budget.")
    try:
        text_bytes = len(text.encode("utf-8"))
    except UnicodeError:
        raise fail(502, "provider_response_invalid", "The provider returned invalid text.") from None
    if text_bytes > MAX_TEXT_BYTES:
        raise fail(502, "provider_text_too_large", "The provider text exceeded the gateway limit.")
    usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}

    def tokens(name: str) -> int | None:
        value = usage.get(name)
        return value if type(value) is int and 0 <= value <= 100_000_000 else None

    return {
        "schema": "MathScope.AIChat/1",
        "status": "AI_DRAFT",
        "provider": request.provider,
        "model": request.model.replace(request.api_key.get_secret_value(), "[redacted]"),
        "text": text,
        "usage": {"inputTokens": tokens("input_tokens"), "outputTokens": tokens("output_tokens")},
        "truncated": truncated,
        "trust": {"isEvidence": False, "maySetFormalPass": False, "mayPromoteEvidence": False},
    }


@router.post("/chat")
async def chat(request: Request, response: Response) -> dict[str, Any]:
    response.headers.update(NO_STORE)
    payload = await read_request(request)
    capacity.acquire()
    try:
        async with asyncio.timeout(PROVIDER_TIMEOUT_SECONDS):
            data = await call_provider(payload)
        return plain_reply(payload, data)
    except (TimeoutError, httpx.TimeoutException):
        raise fail(504, "provider_timeout", "The provider did not finish before the gateway timeout. No retry was sent.") from None
    except httpx.HTTPError:
        raise fail(502, "provider_connection_failed", "The provider connection failed. No retry was sent.") from None
    finally:
        capacity.release()
