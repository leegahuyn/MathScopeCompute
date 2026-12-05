"""HTTP isolation boundaries for the optional AI page; never calls a provider."""
from html.parser import HTMLParser

import pytest
from fastapi.testclient import TestClient

from app import ai_gateway as gateway
from app.main import app


client = TestClient(app)


class DocumentAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.script_depth = 0
        self.inline_script = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.elements.append((tag, attributes))
        if tag == "script":
            self.script_depth += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self.script_depth -= 1

    def handle_data(self, data):
        if self.script_depth and data.strip():
            self.inline_script.append(data)


@pytest.fixture(autouse=True)
def no_provider_calls(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Serving workspace assets must not call an AI provider")

    monkeypatch.setattr(gateway, "call_provider", forbidden)


@pytest.mark.parametrize("path,media_type", [
    ("/v1/ai/workspace", "text/html"),
    ("/v1/ai/assets/workspace.js", "text/javascript"),
    ("/v1/ai/assets/workspace.css", "text/css"),
])
def test_workspace_assets_have_strict_security_headers(path, media_type):
    response = client.get(path)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith(media_type)
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["cross-origin-opener-policy"] == "same-origin"
    assert response.headers["cross-origin-resource-policy"] == "same-origin"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    csp = dict(part.strip().split(" ", 1) for part in response.headers["content-security-policy"].split(";"))
    for directive in ("default-src", "img-src", "font-src", "object-src", "worker-src", "base-uri", "form-action", "frame-ancestors"):
        assert csp[directive] == "'none'"
    for directive in ("script-src", "style-src", "connect-src"):
        assert csp[directive] == "'self'"
    assert "unsafe-inline" not in response.headers["content-security-policy"]
    assert "unsafe-eval" not in response.headers["content-security-policy"]
    assert "set-cookie" not in response.headers


def test_workspace_is_static_and_never_interpolates_query_values():
    baseline = client.get("/v1/ai/workspace").content
    for parameters in [
        {"provider": "openai", "lang": "ko"},
        {"provider": '<script>alert("injection")</script>', "lang": '" onload="bad()'},
        {"api_key": "secret-must-not-be-reflected", "prompt": "private-question", "return_url": "https://attacker.invalid"},
    ]:
        response = client.get("/v1/ai/workspace", params=parameters)
        assert response.status_code == 200
        assert response.content == baseline


def test_page_has_only_project_owned_assets_and_no_native_secret_serialization():
    audit = DocumentAudit()
    audit.feed(client.get("/v1/ai/workspace").text)
    scripts = [attrs for tag, attrs in audit.elements if tag == "script"]
    styles = [attrs for tag, attrs in audit.elements if tag == "link"]
    assert scripts == [{"src": "/v1/ai/assets/workspace.js", "defer": None}]
    assert styles == [{"rel": "stylesheet", "href": "/v1/ai/assets/workspace.css"}]
    assert not audit.inline_script
    for tag, attrs in audit.elements:
        assert tag not in {"iframe", "object", "embed", "style"}
        assert "style" not in attrs
        assert not any(name.lower().startswith("on") for name in attrs)
        if tag in {"input", "textarea"}:
            assert "name" not in attrs
        if tag == "a" and attrs.get("target") == "_blank":
            assert {"noopener", "noreferrer"} <= set(attrs.get("rel", "").split())
    key = next(attrs for tag, attrs in audit.elements if attrs.get("id") == "api-key")
    assert key["type"] == "password"
    assert key["autocomplete"] == "off"
    assert "value" not in key


@pytest.mark.parametrize("name", ["missing.js", "workspace.html", "ai_gateway.py", "%2e%2e%2fai_gateway.py", "workspace.js%2f..%2f..%2fai_gateway.py"])
def test_asset_allowlist_cannot_serve_arbitrary_files(name):
    response = client.get("/v1/ai/assets/" + name)
    assert response.status_code == 404
    assert "SYSTEM_INSTRUCTIONS" not in response.text


def test_capabilities_points_to_isolated_workspace():
    response = client.get("/v1/ai/capabilities")
    assert response.status_code == 200
    capabilities = response.json()
    assert capabilities["workspaceEndpoint"] == "/v1/ai/workspace"
    assert capabilities["browserCredentialSurface"] == "isolated same-origin workspace only"
    assert capabilities["automaticRequests"] is False
    assert capabilities["fullSessionUpload"] is False
