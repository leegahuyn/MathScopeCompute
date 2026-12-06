#!/usr/bin/env python3
"""Check migration integrity and Pages paths without network or browser mocks.

This checks exported source/evidence bytes, the generated files that consume
them, crawlable metadata, and local dependency closure. It does not substitute
for live browser, remote CORS, or actual search-engine indexing verification.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "web/site-source"
PUBLIC = "https://leegahuyn.github.io/MathScopeCompute/"
BASE = "/MathScopeCompute/"
SCRIPT = re.compile(rb"<script\b([^>]*)>([\s\S]*?)</script\s*>", re.I)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Document(HTMLParser):
    def __init__(self, text: str):
        super().__init__(convert_charrefs=True)
        self.ids: Counter[str] = Counter()
        self.controls: Counter[str] = Counter()
        self.refs: list[tuple[str, str, str]] = []
        self.meta: dict[str, list[str]] = {}
        self.canonicals: list[str] = []
        self.alternates: dict[str, str] = {}
        self.scripts: list[dict[str, str | None]] = []
        self.lang = ""
        self.base = ""
        self.title = ""
        self.in_title = False
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids[attrs["id"]] += 1
        if tag in {"input", "button", "select", "textarea"}:
            self.controls[tag] += 1
        if tag == "html":
            self.lang = attrs.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "base":
            self.base = attrs.get("href", "")
        elif tag == "meta":
            key = attrs.get("name", attrs.get("property", "")).lower()
            self.meta.setdefault(key, []).append(attrs.get("content", ""))
        elif tag == "link":
            rel = attrs.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(attrs.get("href", ""))
            if "alternate" in rel and attrs.get("hreflang"):
                self.alternates[attrs["hreflang"]] = attrs.get("href", "")
        elif tag == "script":
            self.scripts.append(attrs)
        for attribute in ("src", "href", "action", "poster"):
            value = attrs.get(attribute)
            if value:
                self.refs.append((tag, attribute, value))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


class Audit:
    def __init__(self, site: Path):
        self.site = site.resolve()
        self.errors: list[str] = []
        self.checks = 0

    def require(self, condition: bool, message: str):
        self.checks += 1
        if not condition:
            self.errors.append(message)

    def file(self, relative: str) -> Path:
        path = (self.site / relative).resolve()
        if not path.is_relative_to(self.site):
            raise ValueError(f"File escapes site directory: {relative}")
        return path

    def match_file(self, relative: str, expected: str, label: str) -> bytes:
        path = self.file(relative)
        self.require(path.is_file(), f"Missing {label}: {relative}")
        if not path.is_file():
            return b""
        content = path.read_bytes()
        self.require(digest(content) == expected, f"SHA-256 mismatch for {label}: {relative}")
        return content

    def local_link(self, value: str, page_url: str) -> str | None:
        if value.startswith(("#", "mailto:", "tel:", "data:", "blob:", "javascript:")):
            return None
        target = urlsplit(urljoin(page_url, value))
        if target.netloc != "leegahuyn.github.io":
            self.require("websitepublisher.ai" not in target.netloc,
                         f"Runtime reference still uses WebsitePublisher: {value}")
            return None
        self.require(target.path.startswith(BASE), f"Local reference escapes project base: {value}")
        if not target.path.startswith(BASE):
            return None
        relative = unquote(target.path[len(BASE):])
        if not relative or relative.endswith("/"):
            relative += "index.html"
        path = self.file(relative)
        self.require(path.is_file(), f"Broken local reference {value} from {page_url}")
        return relative

    def run(self):
        manifest_path = self.site / "migration-manifest.json"
        if not manifest_path.is_file():
            raise ValueError("Build first: migration-manifest.json is missing")
        manifest = json.loads(manifest_path.read_text())
        export_bytes = (SOURCE / "export-manifest.json").read_bytes()
        export = json.loads(export_bytes)
        self.require(manifest["schema"] == "MathScope.PagesMigration/1", "Unexpected build manifest schema")
        self.require(manifest["base_path"] == BASE, "Incorrect project base path")
        self.require(manifest["public_base"] == PUBLIC, "Incorrect published origin/base")
        self.require(manifest["source_manifest_sha256"] == digest(export_bytes), "Source inventory changed")
        self.require(export["page_count"] == 5 and export["public_asset_count"] == 51,
                     "Migration does not account for all five pages and 51 assets")
        self.require(export["private_asset_count"] == 0, "Private assets must not be published")

        source_entries = {entry["relative_path"]: entry for entry in export["entries"]}
        source_scripts: dict[str, list[re.Match[bytes]]] = {}
        source_docs: dict[str, Document] = {}
        for entry in export["entries"]:
            source_file = SOURCE / entry["relative_path"]
            self.require(source_file.is_file(), f"Missing tracked source {entry['relative_path']}")
            if not source_file.is_file():
                continue
            raw = source_file.read_bytes()
            self.require(len(raw) == entry["size_bytes"] and digest(raw) == entry["sha256"],
                         f"Tracked source changed: {entry['relative_path']}")
            if entry["kind"] == "page":
                source_scripts[entry["relative_path"]] = list(SCRIPT.finditer(raw))
                source_docs[entry["relative_path"]] = Document(raw.decode("utf-8"))

        self.require(len(manifest["assets"]) == 51, "Not all public assets are preserved")
        for entry in manifest["assets"]:
            expected = source_entries[entry["source_relative_path"]]
            self.require(entry["source_sha256"] == expected["sha256"], "Incorrect original asset hash")
            self.require(entry["output_sha256"] == expected["sha256"], "Original asset bytes were modified")
            self.match_file(entry["original_path"], expected["sha256"], "original asset")
            if entry.get("runtime_path"):
                actual = self.match_file(entry["runtime_path"], entry["runtime_sha256"], "runtime asset")
                self.check_transforms((SOURCE / entry["source_relative_path"]).read_bytes(), actual,
                                      entry.get("transforms", []), entry["runtime_path"])

        archived_pages = set()
        for entry in manifest["archives"]:
            self.match_file(entry["output_path"], entry["sha256"], "archive")
            if entry["source_relative_path"] in source_docs:
                archived_pages.add(entry["source_relative_path"])
                self.require(entry["output_path"].endswith(".txt"), "Raw HTML archive should not execute obsolete platform code")
        self.require(archived_pages == set(source_docs), "Not all original public pages are archived")

        for entry in manifest["scripts"]:
            source_page = self.source_key(entry["source_page"])
            block = source_scripts[source_page][entry["source_order"]]
            raw = block.group(2)
            self.require(digest(raw) == entry["source_sha256"], f"Script source hash changed: {entry.get('id')}")
            actual = self.match_file(entry["output_path"], entry["output_sha256"], "executable script")
            self.check_transforms(raw, actual, entry.get("transforms", []), entry["output_path"])

        for entry in manifest.get("helpers", []):
            self.match_file(entry["output_path"], entry["sha256"], "presentation/attribution helper")

        data_ids: dict[str, set[str]] = {}
        for entry in manifest["data"]:
            source_page = self.source_key(entry["source_page"])
            block = source_scripts[source_page][entry["source_order"]]
            raw = block.group(2)
            data_ids.setdefault(source_page, set()).add(entry["id"])
            self.require(digest(raw) == entry["source_sha256"], f"Evidence payload source changed: {entry['id']}")
            stored = self.match_file(entry["raw_path"], entry["raw_sha256"], "evidence payload")
            self.require(stored == raw, f"Evidence payload bytes changed: {entry['id']}")
            hydrator = self.match_file(entry["hydrator_path"], entry["hydrator_sha256"], "payload hydrator")
            match = re.search(r"\b(?:const|let|var)\s+chunks\s*=\s*", hydrator.decode("utf-8"))
            self.require(bool(match), f"Cannot inspect synchronous hydration: {entry['id']}")
            if match:
                chunks, _ = json.JSONDecoder().raw_decode(hydrator.decode("utf-8")[match.end():])
                self.require(isinstance(chunks, list) and all(isinstance(v, str) for v in chunks), "Invalid hydration data")
                self.require("".join(chunks).encode("utf-8") == raw,
                             f"Hydration changes research/evidence bytes: {entry['id']}")

        main_source = source_docs["pages/v0.3.1.html"]
        expected_data_ids = {s["id"] for s in main_source.scripts
                             if s.get("type") in {"application/json", "application/octet-stream"}}
        self.require(data_ids.get("pages/v0.3.1.html", set()) == expected_data_ids,
                     "Main page's 23 evidence/locale data nodes were not all preserved")

        converted_sources = set()
        documents: dict[str, Document] = {}
        for entry in manifest["pages"]:
            raw = self.match_file(entry["output_path"], entry["output_sha256"], "page")
            if not raw:
                continue
            document = Document(raw.decode("utf-8"))
            documents[entry["output_path"]] = document
            self.require(len(raw) < 2_000_000, f"Initial HTML exceeds Google's 2MB crawl cutoff: {entry['output_path']}")
            self.require(document.canonicals == [entry["canonical"]], f"Incorrect/duplicate canonical: {entry['output_path']}")
            self.require(not document.base, f"A base element would change in-page fragment navigation: {entry['output_path']}")
            self.require(document.meta.get("description", [""])[0].strip() != "", f"Missing description: {entry['output_path']}")
            for property_name in ("og:title", "og:description", "og:url"):
                self.require(len(document.meta.get(property_name, [])) == 1,
                             f"Missing/duplicate {property_name}: {entry['output_path']}")
            robots = ",".join(document.meta.get("robots", [])).lower()
            self.require("noindex" not in robots and "nofollow" not in robots and "index" in robots,
                         f"Page prevents indexing: {entry['output_path']}")
            self.require("wpa-widget" not in document.ids, "Obsolete publisher overlay remains")
            page_url = urljoin(PUBLIC, entry["output_path"])
            if document.base:
                page_url = urljoin(page_url, document.base)
            for _tag, _attr, value in document.refs:
                self.local_link(value, page_url)
            source_key = self.source_key(entry["source_relative_path"])
            if source_key in source_docs:
                converted_sources.add(source_key)
                source_doc = source_docs[source_key]
                for key, count in source_doc.ids.items():
                    if key != "wpa-widget":
                        self.require(document.ids[key] >= count, f"Lost UI/evidence node {key}: {entry['output_path']}")
                for kind, count in source_doc.controls.items():
                    self.require(document.controls[kind] >= count,
                                 f"Lost {kind} controls: {entry['output_path']}")
                self.check_script_order(source_key, document, manifest, entry["output_path"])
        self.require(converted_sources == set(source_docs), "Missing functional conversion of an original page")

        for path, lang in (("index.html", "en"), ("ko/index.html", "ko")):
            self.require(path in documents, f"Missing {lang} full-app entry")
            if path not in documents:
                continue
            doc = documents[path]
            self.require(doc.title.strip() == "MathScope v0.3.1", f"Incorrect product name on {path}")
            self.require(doc.lang == lang, f"Incorrect static language on {path}")
            self.require(set(doc.alternates) >= {"en", "ko", "x-default"}, f"Missing reciprocal language links on {path}")
            self.require("ms-ai-dialog" in doc.ids and "ms-ai-no" in doc.ids and "ms-ai-yes" in doc.ids,
                         f"AI opt-in choice missing: {path}")
        if "index.html" in documents and "ko/index.html" in documents:
            self.require(documents["index.html"].alternates == documents["ko/index.html"].alternates,
                         "English/Korean alternate links are not reciprocal")

        sitemap = self.site / "sitemap.xml"
        self.require(sitemap.is_file(), "Sitemap missing")
        if sitemap.is_file():
            tree = ET.fromstring(sitemap.read_bytes())
            locations = [element.text for element in tree.iter() if element.tag.endswith("}loc")]
            self.require(PUBLIC in locations and PUBLIC + "ko/" in locations, "Sitemap lacks language entries")
            for location in locations:
                self.local_link(location or "", PUBLIC)
        for name in (".nojekyll", "llms.txt", "LICENSE", "THIRD_PARTY_NOTICES.md",
                     "LICENSES/Apache-2.0.txt", "LICENSES/GPL-2.0-or-later.txt",
                     "research-ide/THIRD_PARTY_NOTICES.md", "licenses.html"):
            self.require((self.site / name).is_file(), f"Missing publication file: {name}")

        report = {"schema": "MathScope.PagesCheck/1", "checks": self.checks,
                  "passed": not self.errors, "errors": self.errors,
                  "source_pages": 5, "source_assets": 51,
                  "scope": "Offline source integrity, hydration, paths, and indexability metadata; no live browser/CORS/indexing claim"}
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return not self.errors

    @staticmethod
    def source_key(path: str) -> str:
        return path if path.startswith("pages/") else "pages/" + path

    def check_transforms(self, source: bytes, result: bytes, transforms: list[dict], label: str):
        text = source.decode("utf-8")
        for transform in transforms:
            old, new = transform["from"], transform["to"]
            self.require(text.count(old) == transform["count"], f"Transformation count changed: {label}")
            text = text.replace(old, new)
        self.require(text.encode("utf-8") == result, f"Undeclared executable/source changes: {label}")

    def check_script_order(self, source_page: str, document: Document, manifest: dict, label: str):
        ordered = []
        for entry in manifest["scripts"]:
            if self.source_key(entry["source_page"]) != source_page:
                continue
            matches = [(i, script) for i, script in enumerate(document.scripts)
                       if script.get("src") == BASE + entry["output_path"]]
            self.require(len(matches) == 1, f"Generated executable loaded more/less than once: {label}/{entry['output_path']}")
            if not matches:
                continue
            index, script = matches[0]
            actual_type = script.get("type") or "text/javascript"
            self.require(actual_type == entry["type"], f"Classic/module execution type changed: {entry['output_path']}")
            self.require("async" not in script and "defer" not in script,
                         f"Externalization changed script timing: {entry['output_path']}")
            ordered.append((entry["source_order"], index))
        for entry in manifest["data"]:
            if self.source_key(entry["source_page"]) != source_page:
                continue
            matches = [(i, script) for i, script in enumerate(document.scripts) if script.get("id") == entry["id"]]
            self.require(len(matches) == 1, f"Data node duplicated/missing: {label}/{entry['id']}")
            if not matches:
                continue
            index, script = matches[0]
            self.require(script.get("type") == entry["type"] and not script.get("src"),
                         f"Evidence must remain an inert data node: {entry['id']}")
            next_script = document.scripts[index + 1] if index + 1 < len(document.scripts) else {}
            self.require(next_script.get("src") == BASE + entry["hydrator_path"]
                         and "async" not in next_script and "defer" not in next_script
                         and next_script.get("type", "text/javascript") == "text/javascript",
                         f"Evidence not hydrated synchronously before consumers: {entry['id']}")
            ordered.append((entry["source_order"], index))
        indices = [index for _, index in sorted(ordered)]
        self.require(indices == sorted(indices) and len(indices) == len(set(indices)),
                     f"Executable/data source order changed: {label}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    options = parser.parse_args()
    try:
        return 0 if Audit(options.site).run() else 1
    except (ValueError, KeyError, OSError, IndexError, ET.ParseError) as error:
        print(f"Pages validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
