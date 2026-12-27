#!/usr/bin/env python3
"""Build the archived MathScope site for GitHub Pages, using only locked local files.

This deliberately is not a bundler. Script order, inert data, mathematical code,
and evidence are preserved. Hosting URLs, presentation metadata and the current
Explore renderer are adapted. Run: python tools/build_github_pages.py --output _site
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import pathlib
import re
import shutil
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit


REPO = pathlib.Path(__file__).resolve().parents[1]
SOURCE_BASE = "https://project29770.websitepublisher.ai/"
CDN_BASE = "https://cdn.websitepublisher.ai/custom/wid29770/"
SCRIPT = re.compile(rb"<script\b([^>]*)>(.*?)</script\s*>", re.I | re.S)
TAG = re.compile(r"<[A-Za-z][^>]*>")
URL_ATTR = re.compile(r"(\b(?:src|href|action|poster)\s*=\s*)([\"'])(.*?)(\2)", re.I | re.S)
PLATFORM_GUARD_SHA = "8a7548e80c7ae52888b392188adc0c0493faa454a6f5d54b7b19cafbc2bb91c3"
DATA_TYPES = {"application/json", "application/octet-stream"}
PAGE_ROUTES = {
    "v0.3.1.html": "index.html",
    "v0.3.1-en.html": "v0.3.1-en.html",
    "index.html": "stable-v0.2.1.1.html",
    "desktop-source.html": "desktop-source.html",
    "m3-picard-audit.html": "m3-picard-audit.html",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def adapt_explore_renderer(raw: bytes, transforms: list[dict]) -> bytes:
    """Apply a replayable display-only patch to the current Pages workspace."""
    text = raw.decode()
    start = text.index("function makeSafeRenderer(el){")
    factory = text[start:text.index("function disposeSceneTree(root){", start)]
    if sha(factory.encode()) != "61611396b08a46dd6683feccb02280ee5e496f2147778c9419171bc48837544c":
        raise ValueError("Review the changed Explore renderer before replacing it")
    renderer = (REPO / "web/pages/explore-cpu.js").read_text(encoding="utf-8")
    replacements = [
        (factory, renderer + "\n", 1),
        # All eight labs rebuild their display group after a parameter change.
        ("function clearLabGroup(host){", "function clearLabGroup(host){\n  host?.renderer.invalidate?.();", 1),
        # Pointer handlers belong to the new renderer on every visit, not the permanent host.
        ("host.el.dataset.ifcPickingReady", "host.renderer.domElement.dataset.ifcPickingReady", 2),
        ("h.renderer.isFallback?'status':'img'", "h.renderer.isCpuRenderer?'group':h.renderer.isFallback?'status':'img'", 1),
        ("if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/Math.max(1,h);camera.updateProjectionMatrix();",
         "if(!w||!h)return;renderer.setSize(w,h,false);resizeLabCamera(camera,w,h);", 1),
    ]
    for old, new, count in replacements:
        if text.count(old) != count:
            raise ValueError("Unexpected Explore display anchor: " + old[:60])
        text = text.replace(old, new)
        transforms.append({"from": old, "to": new, "count": count})
    return text.encode()


class ScriptAttributes(HTMLParser):
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.attrs = dict(attrs)


def attributes(raw: bytes) -> dict[str, str | None]:
    parser = ScriptAttributes()
    parser.feed((b"<script" + raw + b">").decode())
    return parser.attrs


def attr_string(attrs: dict[str, str | None]) -> str:
    return "".join(" " + key + ("" if value is None else '="' + html.escape(value, quote=True) + '"')
                   for key, value in attrs.items())


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", value)


class Builder:
    def __init__(self, source: pathlib.Path, output: pathlib.Path, base_path: str, origin: str):
        self.source, self.output = source.resolve(), output.resolve()
        self.base = "/" + base_path.strip("/") + "/"
        self.origin = origin.rstrip("/")
        self.public = self.origin + self.base
        if self.output in (REPO, self.source) or self.output in self.source.parents or self.output in REPO.parents:
            raise ValueError("Output must be a separate generated directory")
        raw_manifest = (self.source / "export-manifest.json").read_bytes()
        self.source_manifest = json.loads(raw_manifest)
        if self.source_manifest["private_asset_count"] != 0:
            raise ValueError("This export must contain public assets only")
        self.entries = {entry["relative_path"]: entry for entry in self.source_manifest["entries"]}
        self.manifest = {
            "schema": "MathScope.PagesMigration/1",
            "base_path": self.base,
            "public_base": self.public,
            "source_manifest_sha256": sha(raw_manifest),
            "source_exported_at": self.source_manifest["exported_at"],
            "pages": [], "scripts": [], "data": [], "assets": [], "archives": [],
            "removed_platform_scripts": [], "helpers": [],
            "route_mapping": PAGE_ROUTES,
        }
        self.asset_routes: dict[str, str] = {}
        self.google_site_verification = ""
        verification_path = REPO / "web/pages/search-console.json"
        if verification_path.is_file():
            verification = json.loads(verification_path.read_text(encoding="utf-8"))
            if verification.get("property_url") == self.public:
                token = verification.get("google_site_verification")
                if not isinstance(token, str) or not token or token != token.strip():
                    raise ValueError("Search Console verification needs the exact public token")
                self.google_site_verification = token

    def write(self, path: str, data: bytes) -> str:
        if ".." in pathlib.PurePosixPath(path).parts or pathlib.PurePosixPath(path).is_absolute():
            raise ValueError("Unsafe generated path: " + path)
        target = self.output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return sha(data)

    def verify_sources(self) -> None:
        for path, entry in self.entries.items():
            raw = (self.source / path).read_bytes()
            if len(raw) != entry["size_bytes"] or sha(raw) != entry["sha256"]:
                raise ValueError("Source integrity mismatch: " + path)
        if sum(e["kind"] == "page" for e in self.entries.values()) != 5:
            raise ValueError("Expected all five WebsitePublisher pages")
        if sum(e["kind"] == "asset" for e in self.entries.values()) != 51:
            raise ValueError("Expected all 51 WebsitePublisher assets")

    def page_url(self, slug: str) -> str:
        return self.base + ("" if slug == "v0.3.1.html" else PAGE_ROUTES[slug])

    def rewrite_url(self, url: str) -> str:
        value = html.unescape(url)
        if value.startswith(CDN_BASE):
            rest = value[len(CDN_BASE):]
            name, separator, query = rest.partition("?")
            return self.base + self.asset_routes.get(name, "assets/" + name) + (separator + query if separator else "")
        split = urlsplit(value)
        if split.netloc == "project29770.websitepublisher.ai":
            route = split.path.strip("/")
            if not route:
                path = self.base
            elif route in PAGE_ROUTES:
                path = self.page_url(route)
            elif route + ".html" in PAGE_ROUTES:
                path = self.page_url(route + ".html")
            else:
                return value
            return urlunsplit(("", "", path, split.query, split.fragment))
        if not split.netloc and split.path.startswith("/") and split.path[1:] in PAGE_ROUTES:
            return urlunsplit(("", "", self.page_url(split.path[1:]), split.query, split.fragment))
        return value

    def rewrite_markup_urls(self, text: str) -> str:
        def tag_replace(match: re.Match[str]) -> str:
            return URL_ATTR.sub(lambda attr: attr.group(1) + attr.group(2) +
                                html.escape(self.rewrite_url(attr.group(3)), quote=True) + attr.group(4), match.group())
        return TAG.sub(tag_replace, text)

    def rewrite_runtime(self, raw: bytes) -> tuple[bytes, list[dict]]:
        """An allowlist of actual local navigation strings, never evidence URLs."""
        replacements = [
            ("/desktop-source.html", self.base + "desktop-source.html"),
            ("page:'/v0.3.1.html'", "page:'" + self.base + "'"),
            ("page:'/v0.3.1-en.html'", "page:'" + self.base + "v0.3.1-en.html'"),
        ]
        changes = []
        for old, new in replacements:
            count = raw.count(old.encode())
            if count:
                raw = raw.replace(old.encode(), new.encode())
                changes.append({"from": old, "to": new, "count": count})
        return raw, changes

    def copy_assets(self) -> None:
        adapted = {"js/mathscope-app.js", "desktop/bootstrap-powershell.txt",
                   "desktop/native-acceptance-powershell.txt", "desktop/QA.md",
                   "cloud/bootstrap-render.txt", "cloud/server-mjs.txt"}
        self.asset_routes = {entry["asset_id"]: ("runtime-assets/" if entry["asset_id"] in adapted else "assets/") + entry["asset_id"]
                             for entry in self.entries.values() if entry["kind"] == "asset"}
        for relative, entry in self.entries.items():
            if entry["kind"] != "asset":
                continue
            raw = (self.source / relative).read_bytes()
            original = "assets/" + entry["asset_id"]
            record = {"source_relative_path": relative, "original_path": original,
                      "source_sha256": sha(raw), "output_sha256": self.write(original, raw),
                      "size_bytes": len(raw), "transforms": []}
            changed = raw
            if entry["asset_id"] == "js/mathscope-app.js":
                changed, record["transforms"] = self.rewrite_runtime(raw)
            elif entry["asset_id"] in ("desktop/bootstrap-powershell.txt", "cloud/bootstrap-render.txt"):
                old, new = CDN_BASE.encode(), (self.public + "assets/").encode()
                count = raw.count(old)
                changed = raw.replace(old, new)
                if count:
                    record["transforms"] = [{"from": CDN_BASE, "to": self.public + "assets/", "count": count}]
                if entry["asset_id"] == "cloud/bootstrap-render.txt":
                    old = "$BASE/server-mjs.txt"
                    new = self.public + "runtime-assets/cloud/server-mjs.txt"
                    count = changed.count(old.encode())
                    changed = changed.replace(old.encode(), new.encode())
                    record["transforms"].append({"from": old, "to": new, "count": count})
            elif entry["asset_id"] in ("desktop/native-acceptance-powershell.txt", "desktop/QA.md"):
                target = "desktop/bootstrap-powershell.txt" if entry["asset_id"].endswith("powershell.txt") else "desktop/native-acceptance-powershell.txt"
                old, new = CDN_BASE + target, self.public + self.asset_routes[target]
                count = raw.count(old.encode())
                changed = raw.replace(old.encode(), new.encode())
                record["transforms"] = [{"from": old, "to": new, "count": count}]
            elif entry["asset_id"] == "cloud/server-mjs.txt":
                old, new = SOURCE_BASE.rstrip("/"), self.origin
                count = raw.count(old.encode())
                changed = raw.replace(old.encode(), new.encode())
                record["transforms"] = [{"from": old, "to": new, "count": count}]
            if changed != raw:
                runtime = "runtime-assets/" + entry["asset_id"]
                record.update(runtime_path=runtime, runtime_sha256=self.write(runtime, changed))
                self.asset_routes[entry["asset_id"]] = runtime
            else:
                self.asset_routes[entry["asset_id"]] = original
            self.manifest["assets"].append(record)

    def externalize(self, slug: str, raw: bytes) -> bytes:
        pieces, previous = [], 0
        stem = pathlib.PurePosixPath(slug).stem
        for order, match in enumerate(SCRIPT.finditer(raw)):
            pieces.append(raw[previous:match.start()])
            previous = match.end()
            attrs, body = attributes(match.group(1)), match.group(2)
            kind, ident = attrs.get("type") or "text/javascript", attrs.get("id")
            removed = (sha(body) == PLATFORM_GUARD_SHA or "data-wp-pv" in attrs or
                       (attrs.get("src") or "").startswith("https://cdn.websitepublisher.ai/wpe/") or
                       re.fullmatch(rb"\s*hostname\s*=\s*['\"]//project29770.websitepublisher.ai['\"];?\s*", body))
            if removed:
                self.manifest["removed_platform_scripts"].append({"source_page": "pages/" + slug,
                    "source_order": order, "id": ident, "source_sha256": sha(body), "src": attrs.get("src")})
                continue
            if attrs.get("src"):
                attrs["src"] = self.rewrite_url(attrs["src"])
                pieces.append(("<script" + attr_string(attrs) + "></script>").encode())
                continue
            if kind == "importmap":
                pieces.append(match.group())  # Browser import maps must remain inline.
                continue
            name = f"{order:02d}-" + safe_name(ident or "inline")
            if kind in DATA_TYPES:
                if not ident:
                    raise ValueError("Inert data needs its original DOM id")
                suffix = ".json" if kind == "application/json" else ".txt"
                data_path = f"data/{stem}/{name}{suffix}"
                self.write(data_path, body)
                text = body.decode("utf-8")
                chunks = [text[i:i + 262144] for i in range(0, len(text), 262144)] or [""]
                encoded = json.dumps(chunks, ensure_ascii=False).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
                hydrator = ("/* Exact inert data; source SHA-256 " + sha(body) + " */\n(() => {\n"
                            '  "use strict";\n  const node = document.getElementById(' + json.dumps(ident) + ");\n"
                            '  if (!node) throw new Error("Missing original data node");\n'
                            "  const chunks = " + encoded + ";\n  node.textContent = chunks.join(\"\");\n})();\n").encode()
                hydration_path = f"scripts/data/{stem}/{name}.js"
                self.manifest["data"].append({"source_page": "pages/" + slug, "source_order": order,
                    "id": ident, "type": kind, "source_sha256": sha(body), "size_bytes": len(body),
                    "raw_path": data_path, "raw_sha256": sha(body), "hydrator_path": hydration_path,
                    "hydrator_sha256": self.write(hydration_path, hydrator), "chunk_count": len(chunks),
                    "hydration_encoding": "JSON string chunks"})
                pieces.append(("<script" + attr_string(attrs) + "></script>\n<script src=\"" + self.base +
                               hydration_path + '\"></script>').encode())
                continue
            changed, transforms = self.rewrite_runtime(body)
            if slug == "v0.3.1.html" and ident == "ms-public-core-app":
                changed = adapt_explore_renderer(changed, transforms)
                name += "-" + sha(changed)[:12]
            path = f"scripts/{stem}/{name}" + (".mjs" if kind == "module" else ".js")
            self.manifest["scripts"].append({"source_page": "pages/" + slug, "source_order": order,
                "id": ident, "type": kind, "source_sha256": sha(body), "source_size_bytes": len(body),
                "output_path": path, "output_sha256": self.write(path, changed),
                "output_size_bytes": len(changed), "transforms": transforms})
            attrs["src"] = self.base + path
            pieces.append(("<script" + attr_string(attrs) + "></script>").encode())
        pieces.append(raw[previous:])
        return b"".join(pieces)

    def intro(self, language: str, current: bool) -> str:
        if not current:
            return ('<nav class="ms-pages-archive-nav" translate="no" style="padding:10px 16px;background:#102b38;color:#e4f5f8">'
                    '<a style="color:#9ee9e3" href="' + self.base + '?lang=en">MathScope v0.3.1 · English</a> · '
                    '<a style="color:#9ee9e3" href="' + self.base + 'ko/">한국어</a> · '
                    '<a style="color:#9ee9e3" href="' + self.base + 'archive/websitepublisher/">Source archive</a></nav>')
        hidden_en, hidden_ko = (" hidden", "") if language == "ko" else ("", " hidden")
        return '''<section id="ms-pages-intro" translate="no" aria-label="MathScope project overview" style="padding:12px 18px;background:#081b27;color:#d7eef5;border-bottom:1px solid #28505a;font:13px/1.5 system-ui,sans-serif">
<h1 style="font-size:18px;margin:0 0 5px">MathScope v0.3.1</h1>
<p data-pages-language="en"''' + hidden_en + ''' style="margin:4px 0">An open mathematical research workspace with CPU visualization, reproducible Python examples, and Lean verification records. Use it without AI, or choose a cloud provider in the optional AI setup.</p>
<p data-pages-language="ko"''' + hidden_ko + ''' style="margin:4px 0">CPU 시각화, 재현 가능한 Python 예제와 Lean 검증 기록을 제공하는 공개 수학 연구 작업 공간입니다. AI 없이 사용하거나, 선택 사항인 AI 설정에서 클라우드 제공자를 고를 수 있습니다.</p>
<p id="ms-pages-cloud-lsp-note-en" data-pages-language="en"''' + hidden_en + ''' style="margin:8px 0;color:#f2d38b">Cloud Lean live editing is experimental: the current 512 MB server can run out of memory and disconnect. Use <a href="''' + self.base + '''desktop-source.html" style="color:#9ee9e3">Private Desktop Mode</a> for longer editing sessions; Final Verify remains available for the pinned C-014 sample.</p>
<p id="ms-pages-cloud-lsp-note-ko" data-pages-language="ko"''' + hidden_ko + ''' style="margin:8px 0;color:#f2d38b">클라우드 Lean 실시간 편집은 실험 기능입니다. 현재 512MB 서버는 메모리 부족으로 연결이 끊길 수 있습니다. 긴 편집 작업에는 <a href="''' + self.base + '''desktop-source.html" style="color:#9ee9e3">비공개 데스크톱 모드</a>를 이용해 주세요. 고정된 C-014 예제의 최종 검증은 사용할 수 있습니다.</p>
<nav aria-label="Project and language links"><a href="''' + self.base + '''?lang=en" style="color:#9ee9e3" lang="en" hreflang="en">English</a> · <a href="''' + self.base + '''ko/" style="color:#9ee9e3" lang="ko" hreflang="ko">한국어</a> · <a href="https://github.com/leegahuyn/MathScopeCompute" style="color:#9ee9e3">GitHub</a> · <a href="''' + self.base + '''desktop-source.html" style="color:#9ee9e3">Desktop source</a> · <a href="''' + self.base + '''archive/websitepublisher/" style="color:#9ee9e3">Source archive</a> · <a href="''' + self.base + '''licenses.html" style="color:#9ee9e3">Licenses / 라이선스</a></nav></section>
<script src="''' + self.base + '''assets/pages/navigation.js"></script>'''

    def prepare_page(self, slug: str, raw: bytes) -> str:
        text = self.externalize(slug, raw).decode()
        text, widget_count = re.subn(r'<!-- WebsitePublisher\.ai Powered-by Widget -->\s*<div id="wpa-widget".*?</div>\s*</div>\s*', "", text, flags=re.S)
        if widget_count != 1:
            raise ValueError("Expected exactly one publisher widget in " + slug)
        text = re.sub(r"<!-- WPE-DEBUG[^>]*-->", "", text)
        text = re.sub(r"<title\b[^>]*>.*?</title>", "", text, flags=re.I | re.S)
        text = re.sub(r'<meta\b(?=[^>]*(?:name=[\"\'](?:robots|description|keywords)[\"\']|http-equiv=[\"\']content-language[\"\']))[^>]*>', "", text, flags=re.I)
        text = re.sub(r'<meta\b(?=[^>]*property=[\"\']og:(?:title|description|url|type)[\"\'])[^>]*>', "", text, flags=re.I)
        text = re.sub(r'<link\b(?=[^>]*rel=[\"\'](?:canonical|alternate)[\"\'])[^>]*>', "", text, flags=re.I)
        text = re.sub(r"<base\b[^>]*>", "", text, flags=re.I)
        text = re.sub(r"<meta\b(?=[^>]*charset\s*=)[^>]*>", "", text, flags=re.I)
        text = self.rewrite_markup_urls(text)
        if slug == "desktop-source.html":
            # The visible PowerShell command is executable guidance, not an href.
            text = text.replace(CDN_BASE + "desktop/bootstrap-powershell.txt",
                                self.public + "runtime-assets/desktop/bootstrap-powershell.txt")
            text = text.replace('>Manifest</a>', '>Original source manifest</a> <a class="btn" href="' +
                                self.base + 'migration-manifest.json">Migration checksums</a>'
                                '<p>The original source manifest is a historical record. The migration manifest records the exact exported files and the URL adaptations in these download scripts.</p>', 1)
        return text

    def render_page(self, slug: str, template: str, output: str, language: str, current: bool = False) -> None:
        title = "MathScope v0.3.1" if current else {
            "index.html": "MathScope v0.2.1.1 — Stable archive",
            "v0.3.1-en.html": "MathScope v0.3.1 — English archive",
            "desktop-source.html": "MathScope Desktop Source Kit",
            "m3-picard-audit.html": "MathScope M3 Picard Audit",
        }[slug]
        canonical = self.public + ("ko/" if output == "ko/index.html" else "" if current else output)
        description = ("MathScope v0.3.1 is an open mathematical research IDE with CPU visualization, "
                       "reproducible Python examples, Lean verification records, and optional cloud AI.")
        if not current:
            description = {
                "index.html": "Archived MathScope v0.2.1.1 mathematical IDE with its original code and verification scope. Open MathScope v0.3.1 for the current English and Korean workspace.",
                "v0.3.1-en.html": "Preserved earlier English edition of MathScope v0.3.1, with links to the current English and Korean research workspace.",
                "desktop-source.html": "Public MathScope Electron and Lean source kit, installation scripts, and original verification contracts. Native execution uses the documented local environment.",
                "m3-picard-audit.html": "Archived Picard natural-series audit with original stored evidence and conditional bounds. Historical proof statuses retain their original scope.",
            }[slug]
        if language == "ko" and current:
            description = "MathScope v0.3.1은 CPU 시각화, 재현 가능한 Python 예제, Lean 검증 기록과 선택형 클라우드 AI를 제공하는 공개 수학 연구 IDE입니다."
        metadata = ('\n<meta charset="utf-8">\n<title>' + html.escape(title) + '</title>\n'
                    '<meta name="robots" content="index, follow">\n<meta name="description" content="' + html.escape(description, quote=True) + '">\n'
                    '<link rel="canonical" href="' + canonical + '">\n'
                    '<meta property="og:title" content="' + html.escape(title, quote=True) + '">\n'
                    '<meta property="og:description" content="' + html.escape(description, quote=True) + '">\n'
                    '<meta property="og:url" content="' + canonical + '">\n<meta property="og:type" content="website">\n')
        if current and self.google_site_verification:
            metadata += ('<meta name="google-site-verification" content="' +
                         html.escape(self.google_site_verification, quote=True) + '">\n')
        if current:
            metadata += ('<link rel="alternate" hreflang="en" href="' + self.public + '">\n'
                         '<link rel="alternate" hreflang="ko" href="' + self.public + 'ko/">\n'
                         '<link rel="alternate" hreflang="x-default" href="' + self.public + '">\n')
        if output == "ko/index.html":
            metadata += '<script src="' + self.base + 'assets/pages/korean-route.js"></script>\n'
        text = re.sub(r'<html\b[^>]*>', '<html lang="' + language + '">', template, count=1, flags=re.I)
        text = re.sub(r'(<head\b[^>]*>)', lambda m: m.group() + metadata, text, count=1, flags=re.I)
        text = re.sub(r'(<body\b[^>]*>)', lambda m: m.group() + "\n" + self.intro(language, current), text, count=1, flags=re.I)
        raw = text.encode()
        self.manifest["pages"].append({"source_relative_path": "pages/" + slug,
            "source_sha256": self.entries["pages/" + slug]["sha256"], "output_path": output,
            "output_sha256": self.write(output, raw), "size_bytes": len(raw),
            "language": language, "canonical": canonical, "current": current})
        if current and len(raw) >= 2_000_000:
            raise ValueError("Current entry must remain below 2 MB")

    def archive_sources(self) -> None:
        for relative, entry in self.entries.items():
            if entry["kind"] != "page":
                continue
            output = "archive/websitepublisher/" + relative + ".txt"
            raw = (self.source / relative).read_bytes()
            self.manifest["archives"].append({"source_relative_path": relative, "output_path": output,
                                               "sha256": self.write(output, raw), "size_bytes": len(raw)})
        raw = (self.source / "export-manifest.json").read_bytes()
        self.write("archive/websitepublisher/export-manifest.json", raw)
        rows = "".join('<li><a href="' + self.base + item["output_path"] + '">' + html.escape(item["source_relative_path"]) +
                       '</a> · SHA-256 <code>' + item["sha256"] + '</code></li>' for item in self.manifest["archives"])
        assets = "".join('<li><a href="' + self.base + item["original_path"] + '">' + html.escape(item["original_path"]) + '</a></li>' for item in self.manifest["assets"])
        self.write("archive/websitepublisher/index.html", self.simple_page("WebsitePublisher source archive",
            '<p>Byte-identical public MathScope exports. Original HTML is served as plain text; the working migration is linked below. Historical claims and proof statuses retain their original scope.</p>'
            '<p><a href="' + self.base + '">Open MathScope v0.3.1</a> · <a href="' + self.base + 'migration-manifest.json">Migration manifest</a> · '
            '<a href="' + self.base + 'archive/websitepublisher/export-manifest.json">Source manifest</a></p><h2>Five original pages</h2><ul>' + rows + '</ul><h2>51 original assets</h2><ul>' + assets + '</ul>', "archive/websitepublisher/"))

    def simple_page(self, title: str, body: str, path: str) -> bytes:
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>' + html.escape(title) + ' · MathScope v0.3.1</title><meta name="robots" content="index, follow">'
                '<link rel="canonical" href="' + self.public + path + '"><style>body{max-width:960px;margin:40px auto;padding:0 20px;line-height:1.6;font-family:system-ui,sans-serif}code{overflow-wrap:anywhere}li{margin:12px 0}a{color:#075e68}</style></head><body>'
                '<h1>' + html.escape(title) + '</h1>' + body + '</body></html>\n').encode()

    def helpers(self) -> None:
        navigation = '''/* Presentation only: mirror the workspace language without touching research data. */
(() => {
  const base = BASE_PATH;
  const publicBase = PUBLIC_BASE;
  const descriptions = DESCRIPTIONS;
  function update(language) {
    const active = language === 'ko' ? 'ko' : 'en';
    for (const element of document.querySelectorAll('#ms-pages-intro [data-pages-language]')) {
      element.hidden = element.dataset.pagesLanguage !== active;
    }
    const url = new URL(location.href);
    const route = base + (active === 'ko' ? 'ko/' : '');
    if (url.pathname !== route) {
      url.pathname = route;
      history.replaceState(history.state, '', url);
    }
    const canonical = publicBase + (active === 'ko' ? 'ko/' : '');
    document.querySelector('link[rel="canonical"]')?.setAttribute('href', canonical);
    document.querySelector('meta[property="og:url"]')?.setAttribute('content', canonical);
    for (const selector of ['meta[name="description"]', 'meta[property="og:description"]']) {
      document.querySelector(selector)?.setAttribute('content', descriptions[active]);
    }
  }
  document.addEventListener('mathscope:languagechange', event => update(event.detail.language));
  document.addEventListener('DOMContentLoaded', () => update(document.documentElement.dataset.msLanguage), {once:true});
})();
'''
        navigation = navigation.replace("BASE_PATH", json.dumps(self.base)).replace("PUBLIC_BASE", json.dumps(self.public)).replace("DESCRIPTIONS", json.dumps({
            "en": "MathScope v0.3.1 is an open mathematical research IDE with CPU visualization, reproducible Python examples, Lean verification records, and optional cloud AI.",
            "ko": "MathScope v0.3.1은 CPU 시각화, 재현 가능한 Python 예제, Lean 검증 기록과 선택형 클라우드 AI를 제공하는 공개 수학 연구 IDE입니다."
        }, ensure_ascii=False)).encode()
        korean_route = b'''/* A direct Korean route; explicit ?lang=en remains authoritative. */
(() => {
  const url = new URL(location.href);
  if (!['en', 'ko'].includes(url.searchParams.get('lang'))) {
    url.searchParams.set('lang', 'ko');
    history.replaceState(history.state, '', url);
  }
})();
'''
        for path, data in (("assets/pages/navigation.js", navigation), ("assets/pages/korean-route.js", korean_route)):
            self.manifest["helpers"].append({"output_path": path, "sha256": self.write(path, data)})
        for source, target in (("LICENSE", "LICENSE"), ("THIRD_PARTY_NOTICES.md", "THIRD_PARTY_NOTICES.md"),
                               ("research-ide/THIRD_PARTY_NOTICES.md", "RESEARCH_THIRD_PARTY_NOTICES.md"),
                               ("research-ide/THIRD_PARTY_NOTICES.md", "research-ide/THIRD_PARTY_NOTICES.md"),
                               ("docs/LICENSING.md", "docs/LICENSING.md")):
            data = (REPO / source).read_bytes()
            self.manifest["helpers"].append({"source_path": source, "output_path": target, "sha256": self.write(target, data)})
        for source in sorted((REPO / "LICENSES").rglob("*")):
            if source.is_file():
                target = source.relative_to(REPO).as_posix()
                self.manifest["helpers"].append({"source_path": target, "output_path": target,
                    "sha256": self.write(target, source.read_bytes())})

    def discovery_files(self) -> None:
        paths = ["", "ko/", "v0.3.1-en.html", "stable-v0.2.1.1.html", "desktop-source.html", "m3-picard-audit.html", "archive/websitepublisher/", "licenses.html"]
        urls = "".join("  <url><loc>" + html.escape(self.public + path) + "</loc></url>\n" for path in paths)
        self.write("sitemap.xml", ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n').encode())
        self.write("llms.txt", ("# MathScope v0.3.1\n\nAn open mathematical research workspace. English is the default presentation; Korean is available.\n\n"
            "The browser workspace supports CPU visualizations and manual use without AI. Advanced Python compute and Lean verification use separate existing services. Optional AI requires the user to select a provider and enter their own API key in a separate AI workspace.\n\n"
            "Historical evidence, conditional results, OPEN and HOLD statuses are preserved. A deployed website is not a claim that a research conjecture is proved.\n\n"
            "- [English workspace](" + self.public + "?lang=en)\n- [Korean workspace](" + self.public + "ko/)\n"
            "- [Repository](https://github.com/leegahuyn/MathScopeCompute)\n- [Reproducibility](https://github.com/leegahuyn/MathScopeCompute/blob/main/docs/REPRODUCIBILITY.md)\n"
            "- [Desktop source kit](" + self.public + "desktop-source.html)\n- [Original public source archive](" + self.public + "archive/websitepublisher/)\n"
            "- [Migration manifest](" + self.public + "migration-manifest.json)\n- [License and attribution](" + self.public + "docs/LICENSING.md)\n").encode())
        self.write("404.html", self.simple_page("Page not found", '<p><a href="' + self.base + '">Open MathScope v0.3.1</a> · <a href="' + self.base + 'ko/">한국어</a></p>', ""))
        self.write("licenses.html", self.simple_page("License and attribution",
            '<p>Original MathScope software uses the scoped MIT license described in the repository. '
            'Third-party and historical materials retain their existing notices and applicable terms.</p>'
            '<ul><li><a href="' + self.base + 'LICENSE">MathScope MIT license</a></li>'
            '<li><a href="' + self.base + 'LICENSES/Apache-2.0.txt">Apache License 2.0</a></li>'
            '<li><a href="' + self.base + 'LICENSES/GPL-2.0-or-later.txt">GNU GPL version 2 (or later declaration retained)</a></li>'
            '<li><a href="' + self.base + 'THIRD_PARTY_NOTICES.md">Complete third-party notices</a></li>'
            '<li><a href="' + self.base + 'research-ide/THIRD_PARTY_NOTICES.md">Historical research-edition notices</a></li></ul>'
            '<p>Repository-relative paths in the preserved notices refer to the '
            '<a href="https://github.com/leegahuyn/MathScopeCompute">complete source repository</a>. '
            '<a href="https://github.com/leegahuyn/MathScopeCompute/blob/main/docs/LICENSING.md">Read the licensing scope and provenance review</a>.</p>'
            '<p><a href="' + self.base + '">Open MathScope v0.3.1</a></p>', "licenses.html"))
        self.write(".nojekyll", b"")

    def build(self) -> dict:
        self.verify_sources()
        if self.output.exists() and any(self.output.iterdir()):
            if not (self.output / ".mathscope-generated").is_file():
                raise ValueError("Refusing to overwrite an unmarked output directory")
            shutil.rmtree(self.output)
        self.output.mkdir(parents=True, exist_ok=True)
        self.write(".mathscope-generated", b"Generated by tools/build_github_pages.py\n")
        self.copy_assets()
        self.helpers()
        for slug, target in PAGE_ROUTES.items():
            raw = (self.source / "pages" / slug).read_bytes()
            template = self.prepare_page(slug, raw)
            if slug == "v0.3.1.html":
                self.render_page(slug, template, target, "en", True)
                self.render_page(slug, template, "v0.3.1.html", "en", True)
                self.render_page(slug, template, "ko/index.html", "ko", True)
            else:
                self.render_page(slug, template, target, "en" if slug == "v0.3.1-en.html" else "ko")
        self.archive_sources()
        self.discovery_files()
        # Publish only the observer and its reviewed data, never local scratch outputs.
        for name in ("index.html", "strain.js", "strain.css", "strain_exact.csv",
                     "strain_printed.csv", "strain_summary.json", "strain_data.json",
                     "strain.log", "dec.log", "all10777_summary.json",
                     "all10777_data.json", "all10777_exact.csv", "all10777_printed.csv",
                     "post20.log", "decision_exact.csv", "decision_printed.csv",
                     "decision_summary.json", "decision.log", "reach_exact.csv",
                     "reach_printed.csv", "reach_summary.json", "reach.log",
                     "pav_exact.csv", "pav_printed.csv", "pav_summary.json", "pav.log",
                     "tail_exact.csv", "tail_printed.csv",
                     "window_exact.csv", "window_printed.csv", "window_summary.json",
                     "flow_exact.csv", "flow_printed.csv", "flow_summary.json"):
            self.write(f"ns-window/{name}", (REPO / "web/pages/ns-window" / name).read_bytes())
        self.write("migration-manifest.json", json_bytes(self.manifest))
        return {"pages": len(self.manifest["pages"]), "original_assets": len(self.manifest["assets"]),
                "external_scripts": len(self.manifest["scripts"]), "data_payloads": len(self.manifest["data"]),
                "main_html_bytes": (self.output / "index.html").stat().st_size,
                "main_data_payloads": sum(d["source_page"] == "pages/v0.3.1.html" for d in self.manifest["data"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, default=REPO / "web/site-source")
    parser.add_argument("--output", type=pathlib.Path, default=REPO / "_site")
    parser.add_argument("--base-path", default="/MathScopeCompute/")
    parser.add_argument("--public-origin", default="https://leegahuyn.github.io")
    args = parser.parse_args()
    print(json.dumps(Builder(args.source, args.output, args.base_path, args.public_origin).build(), indent=2))


if __name__ == "__main__":
    main()
