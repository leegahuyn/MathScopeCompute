#!/usr/bin/env python3
"""Check public AI routes without an API key or any provider completion call."""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://mathscope-compute.onrender.com"
IDE = "https://project29770.websitepublisher.ai"
ROOT = Path(__file__).resolve().parents[1]


def request(path: str, *, origin: str | None = None, body: bytes | None = None):
    headers = {"Cache-Control": "no-cache"}
    if origin:
        headers["Origin"] = origin
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=body, headers=headers)
    try:
        response = urllib.request.urlopen(req, timeout=40)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        data = response.read(131073)
        if len(data) > 131072:
            raise ValueError("Unexpectedly large deployment-check response")
        return response.status, dict(response.headers.items()), data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Optional JSON receipt path")
    args = parser.parse_args()
    checks = {}
    observations = {}
    for name, path in {
        "workspace.html": "/v1/ai/workspace",
        "workspace.js": "/v1/ai/assets/workspace.js",
        "workspace.css": "/v1/ai/assets/workspace.css",
    }.items():
        status, raw_headers, body = request(path)
        headers = {k.lower(): v for k, v in raw_headers.items()}
        csp = headers.get("content-security-policy", "")
        digest = hashlib.sha256(body).hexdigest()
        checks[name + ":status"] = status == 200
        checks[name + ":source"] = digest == hashlib.sha256((ROOT / "app/ai_web" / name).read_bytes()).hexdigest()
        directives = dict(part.strip().split(" ", 1) for part in csp.split(";") if " " in part.strip())
        checks[name + ":csp"] = all(directives.get(d) == "'none'" for d in (
            "default-src", "base-uri", "form-action", "frame-ancestors", "object-src", "worker-src",
        )) and all(directives.get(d) == "'self'" for d in ("script-src", "style-src", "connect-src"))
        checks[name + ":headers"] = all(headers.get(k) == v for k, v in {
            "cache-control": "no-store", "referrer-policy": "no-referrer",
            "cross-origin-opener-policy": "same-origin", "cross-origin-resource-policy": "same-origin",
            "x-content-type-options": "nosniff", "x-frame-options": "DENY",
        }.items())
        observations[name] = {"status": status, "bytes": len(body), "sha256": digest,
                              "contentSecurityPolicy": csp}
    status, _, body = request("/v1/ai/capabilities")
    capabilities = json.loads(body)
    checks["capabilities"] = status == 200 and capabilities.get("workspaceEndpoint") == "/v1/ai/workspace"
    checks["noAutomaticOrOwnerRequests"] = capabilities.get("automaticRequests") is False and capabilities.get("ownerKeyFallback") is False
    for origin, expected_status, expected_code in [
        (BASE, 422, "invalid_request"), (IDE, 403, "origin_not_allowed"),
    ]:
        # Empty input cannot reach provider transport. No credential is supplied.
        status, _, body = request("/v1/ai/chat", origin=origin, body=b"{}")
        code = json.loads(body).get("detail", {}).get("code")
        checks["origin:" + origin] = status == expected_status and code == expected_code
        observations[origin] = {"status": status, "code": code}
    report = {
        "checkedAt": datetime.now(timezone.utc).isoformat(), "baseUrl": BASE,
        "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
        "observations": observations, "providerCalls": 0,
        "scope": "Public route, exact static-asset, security-header and invalid-request checks; no API key or paid provider request.",
        "limits": ["This does not verify a provider account, model entitlement, billing, or real completion.",
                   "Matching these assets does not establish the deployed commit for every backend file."],
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
