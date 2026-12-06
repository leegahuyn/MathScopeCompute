#!/usr/bin/env python3
"""Import the audited public MathScope snapshot without executing its contents.

The manifest locks every byte. This one-time transport is not part of a Pages
build: subsequent builds use the committed pages and assets, verified offline.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


PROJECT_ID = 29770
PROJECT_HOST = "project29770.websitepublisher.ai"
CDN_HOST = "cdn.websitepublisher.ai"
CDN_PREFIX = "/custom/wid29770/"
REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "web/site-source"
MARKER_NAME = "import-complete.json"
MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 256 * 1024 * 1024
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


class ImportFailure(ValueError):
    """An input does not match the audited snapshot or import boundary."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ImportFailure(message)


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def relative_path(value: object) -> str:
    require(isinstance(value, str) and bool(value), "Missing relative path")
    require(not any(ord(c) < 32 for c in value), "Control character in path")
    require("\\" not in value and "%" not in value, f"Invalid path: {value!r}")
    parts = value.split("/")
    require(all(p not in ("", ".", "..") for p in parts), f"Unsafe path: {value!r}")
    require(not PurePosixPath(value).is_absolute(), f"Absolute path: {value!r}")
    require(parts[0] in ("pages", "assets"), f"Unexpected destination: {value!r}")
    require(all(not p.startswith(".") for p in parts), f"Hidden destination: {value!r}")
    return value


def public_url(value: object) -> str:
    require(isinstance(value, str), "Missing source URL")
    require(not any(ord(c) <= 32 for c in value), "Whitespace/control in URL")
    parsed = urlsplit(value)
    require(parsed.scheme == "https", "Only HTTPS sources are permitted")
    require(parsed.username is None and parsed.password is None, "URL credentials forbidden")
    require(parsed.port in (None, 443), "Non-HTTPS port forbidden")
    require(not parsed.query and not parsed.fragment, "Source URL query/fragment forbidden")
    require(parsed.hostname in (PROJECT_HOST, CDN_HOST), "Unexpected source host")
    decoded_path = unquote(parsed.path)
    require(decoded_path == parsed.path, "Encoded source paths are not in this export")
    require("\\" not in decoded_path, "Backslash in URL path")
    require(all(p not in (".", "..") for p in decoded_path.split("/")), "URL traversal forbidden")
    if parsed.hostname == CDN_HOST:
        require(decoded_path.startswith(CDN_PREFIX), "Unexpected CDN project")
    else:
        require(decoded_path in (
            "/", "/v0.3.1.html", "/v0.3.1-en.html", "/m3-picard-audit.html",
            "/index.html", "/desktop-source.html",
        ), "Unexpected project page")
    return value


def safe_file(root: Path, relative: str) -> Path:
    path = root
    require(not path.is_symlink(), f"Symlink output directory: {path}")
    for part in relative.split("/"):
        path = path / part
        require(not path.is_symlink(), f"Symlink destination: {path}")
    return path


def checked_data(data: bytes, entry: dict) -> bytes:
    label = entry["relative_path"]
    require(len(data) == entry["size_bytes"], f"Size mismatch: {label}")
    require(digest(data) == entry["sha256"], f"SHA-256 mismatch: {label}")
    return data


def checked_file(path: Path, entry: dict) -> bytes:
    require(path.is_file() and not path.is_symlink(), f"Missing regular file: {path}")
    require(path.stat().st_size == entry["size_bytes"], f"Size mismatch: {path}")
    with path.open("rb") as handle:
        return checked_data(handle.read(entry["size_bytes"] + 1), entry)


def load_manifest(path: Path) -> tuple[dict, str]:
    require(path.is_file() and not path.is_symlink(), "Manifest must be a regular file")
    require(path.stat().st_size < 1024 * 1024, "Unexpectedly large manifest")
    raw = path.read_bytes()
    manifest = json.loads(raw, object_pairs_hook=unique_object)
    require(isinstance(manifest, dict), "Manifest must be an object")
    require(manifest.get("project_id") == PROJECT_ID, "Wrong WebsitePublisher project")
    require(manifest.get("page_count") == 5, "Expected all five published pages")
    require(manifest.get("public_asset_count") == 51, "Expected all 51 public assets")
    require(manifest.get("private_asset_count") == 0, "Private assets are not importable")
    entries = manifest.get("entries")
    require(isinstance(entries, list) and len(entries) == 56, "Expected exactly 56 entries")
    by_path = {}
    for entry in entries:
        require(isinstance(entry, dict), "Invalid manifest entry")
        name = relative_path(entry.get("relative_path"))
        require(name not in by_path, f"Duplicate destination: {name}")
        kind = entry.get("kind")
        require(kind in ("page", "asset"), f"Unexpected kind: {name}")
        require(name.startswith("pages/" if kind == "page" else "assets/"), f"Kind/path mismatch: {name}")
        require(entry.get("is_private") is not True, f"Private entry: {name}")
        size = entry.get("size_bytes")
        require(type(size) is int and 0 <= size <= MAX_FILE_BYTES, f"Invalid size: {name}")
        require(isinstance(entry.get("sha256"), str) and bool(SHA256.fullmatch(entry["sha256"])), f"Invalid hash: {name}")
        url = public_url(entry.get("source_url"))
        expected = (
            f"https://{PROJECT_HOST}/{name.removeprefix('pages/')}"
            if kind == "page" else
            f"https://{CDN_HOST}{CDN_PREFIX}{name.removeprefix('assets/')}"
        )
        require(url == expected, f"URL/destination mismatch: {name}")
        if kind == "asset":
            require(entry.get("is_private") is False, f"Asset not explicitly public: {name}")
        by_path[name] = entry
    require(sum(e["kind"] == "page" for e in entries) == 5, "Incorrect page inventory")
    require(sum(e["kind"] == "asset" for e in entries) == 51, "Incorrect asset inventory")
    require(sum(e["size_bytes"] for e in entries) <= MAX_TOTAL_BYTES, "Export exceeds size limit")
    fragments = 0
    for entry in entries:
        expansion = entry.get("public_rendered_expansion")
        if not expansion:
            require(not entry["relative_path"].startswith("assets/_fragment/"), "Missing public fragment proof")
            continue
        fragments += 1
        require(isinstance(expansion, dict), "Invalid fragment proof")
        require(entry["relative_path"].startswith("assets/_fragment/"), "Unexpected fragment destination")
        source = by_path.get(relative_path(expansion.get("source_relative_path")))
        require(source is not None and source["kind"] == "page", "Missing fragment source page")
        require(expansion.get("source_url") == source["source_url"], "Fragment source URL mismatch")
        require(expansion.get("source_sha256") == source["sha256"], "Fragment source hash mismatch")
        require(expansion.get("sha256") == entry["sha256"], "Fragment target hash mismatch")
        require(expansion.get("length_bytes") == entry["size_bytes"], "Fragment length mismatch")
        offset = expansion.get("offset_bytes")
        require(type(offset) is int and offset >= 0, "Invalid fragment offset")
        require(offset + entry["size_bytes"] <= source["size_bytes"], "Fragment exceeds source page")
        require(expansion.get("exact_occurrences") == 1, "Fragment is not an exact unique expansion")
    require(fragments == 14, "Expected exactly 14 public rendered fragments")
    return manifest, digest(raw)


class PublicRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Check before urllib opens the redirect target, not only after fetching.
        public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(entry: dict) -> bytes:
    request = Request(public_url(entry["source_url"]), headers={
        "User-Agent": "MathScope-public-snapshot-import/0.3.1",
        "Accept-Encoding": "identity",
    })
    with build_opener(PublicRedirects()).open(request, timeout=45) as response:
        public_url(response.geturl())
        require(response.status == 200, f"Unexpected HTTP status for {entry['relative_path']}")
        require(response.headers.get("Content-Encoding", "identity").lower() == "identity", "Unexpected content encoding")
        return checked_data(response.read(entry["size_bytes"] + 1), entry)


def marker(manifest: dict, manifest_hash: str) -> dict:
    return {
        "schema_version": 1,
        "project_id": PROJECT_ID,
        "manifest_sha256": manifest_hash,
        "file_count": len(manifest["entries"]),
        "total_size_bytes": sum(e["size_bytes"] for e in manifest["entries"]),
    }


def check_inventory(output: Path, manifest: dict, *, complete: bool) -> None:
    expected = {entry["relative_path"] for entry in manifest["entries"]}
    found = set()
    for folder in ("pages", "assets"):
        root = safe_file(output, folder)
        if root.exists():
            require(root.is_dir(), f"Source directory is not a directory: {root}")
        for path in root.rglob("*"):
            require(not path.is_symlink(), f"Symlink in source inventory: {path}")
            if path.is_file():
                name = path.relative_to(output).as_posix()
                require(name in expected, f"Unlisted source file: {name}")
                found.add(name)
    if complete:
        require(found == expected, "Source inventory is incomplete")


def verify_snapshot(output: Path, manifest: dict, manifest_hash: str) -> None:
    marker_path = safe_file(output, MARKER_NAME)
    require(marker_path.is_file(), "Import completion marker is missing")
    actual = json.loads(marker_path.read_bytes(), object_pairs_hook=unique_object)
    require(actual == marker(manifest, manifest_hash), "Completion marker does not match manifest")
    check_inventory(output, manifest, complete=True)
    for entry in manifest["entries"]:
        checked_file(safe_file(output, entry["relative_path"]), entry)


def import_snapshot(output: Path, manifest: dict, manifest_hash: str, local: Path | None) -> bool:
    marker_path = safe_file(output, MARKER_NAME)
    if marker_path.exists():
        verify_snapshot(output, manifest, manifest_hash)
        return False
    check_inventory(output, manifest, complete=False)
    data_by_path = {}
    entries = sorted(manifest["entries"], key=lambda e: (e["kind"] != "page", bool(e.get("public_rendered_expansion")), e["relative_path"]))
    for entry in entries:
        name = entry["relative_path"]
        destination = safe_file(output, name)
        if destination.exists():
            data = checked_file(destination, entry)
        elif entry.get("public_rendered_expansion"):
            expansion = entry["public_rendered_expansion"]
            source = data_by_path[expansion["source_relative_path"]]
            start = expansion["offset_bytes"]
            data = checked_data(source[start:start + expansion["length_bytes"]], entry)
            require(source.count(data) == 1, f"Fragment expansion is not unique: {name}")
        elif local is not None:
            data = checked_file(safe_file(local, name), entry)
        else:
            data = download(entry)
        data_by_path[name] = data
        print(f"Verified {name} ({len(data)} bytes)", flush=True)
    # Nothing is written until all network/local bytes match the locked snapshot.
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mathscope-import-", dir=output) as temporary:
        staging = Path(temporary)
        for name, data in data_by_path.items():
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        for name in data_by_path:
            target = safe_file(output, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging / name, target)
        staged_marker = staging / MARKER_NAME
        staged_marker.write_text(json.dumps(marker(manifest, manifest_hash), indent=2) + "\n", encoding="utf-8")
        os.replace(staged_marker, marker_path)
    verify_snapshot(output, manifest, manifest_hash)
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_OUTPUT / "export-manifest.json")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--from-directory", type=Path, help="Use an existing export, with no network requests")
    modes.add_argument("--verify-only", action="store_true", help="Check committed files and completion marker offline")
    args = parser.parse_args(argv)
    try:
        manifest, manifest_hash = load_manifest(args.manifest)
        output = args.output.absolute()
        if args.verify_only:
            verify_snapshot(output, manifest, manifest_hash)
            print("Verified all 5 pages and 51 assets offline; snapshot is complete.")
        else:
            changed = import_snapshot(output, manifest, manifest_hash, args.from_directory)
            print("Imported and verified all 5 pages and 51 assets." if changed else "Snapshot already complete; all files verified without downloading.")
        return 0
    except (ImportFailure, OSError, ValueError, KeyError, TypeError) as error:
        print(f"Import stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
