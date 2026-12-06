#!/usr/bin/env python3
"""Build a reviewable WebsitePublisher patch without making any network call.

Usage:
    python web/public-release/build_release.py --base baseline.html --outdir build

All dependencies are in the Python standard library. Inputs beside this script
are read afresh on every invocation. The pinned baseline, unique literal
anchors, scoped script hashes, and untouched original scripts are verified
before any output is written. The output contains no timestamp or host path,
so identical input bytes produce identical artifacts in any output directory.
"""
from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
import tempfile


class BuildError(ValueError):
    pass


def sha256(value: str | bytes) -> str:
    return hashlib.sha256(value.encode("utf-8") if isinstance(value, str) else value).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise BuildError(message)


def json_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON object key: " + key)
        result[key] = value
    return result


def load_json(source: str) -> object:
    return json.loads(source, object_pairs_hook=json_object)


def encoded_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def inline_javascript(source: str) -> str:
    # Escaping the slash preserves a JS string/comment's content while keeping
    # HTML's raw-text parser from terminating a script inside that content.
    result = re.sub(r"</script", lambda match: match.group(0).replace("/", "\\/", 1), source, flags=re.I)
    require(not re.search(r"</script", result, re.I), "Unescaped JavaScript script terminator")
    return result


def inline_catalog(catalog: dict) -> str:
    source = json.dumps(catalog, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for character, escaped in [("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"), ("\u2028", "\\u2028"), ("\u2029", "\\u2029")]:
        source = source.replace(character, escaped)
    require(json.loads(source) == catalog, "Catalog escaping changed JSON values")
    return source


class ScriptInventory(HTMLParser):
    """Locate raw script slices without parsing or reserializing their bodies."""

    def __init__(self, source: str):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [match.end() for match in re.finditer("\n", source)]
        self.scripts: list[dict] = []
        self.current: dict | None = None
        self.feed(source)
        self.close()
        require(self.current is None, "Unclosed script in HTML")

    def absolute_offset(self) -> int:
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "script":
            return
        require(self.current is None, "Nested script boundary")
        opening = self.get_starttag_text()
        start = self.absolute_offset()
        self.current = {"index": len(self.scripts), "attrs": dict(attrs), "start": start, "body_start": start + len(opening), "opening": opening}

    def handle_endtag(self, tag: str) -> None:
        if tag != "script":
            return
        require(self.current is not None, "Script closing tag without opening tag")
        row = self.current
        body_end = self.absolute_offset()
        end = self.source.find(">", body_end) + 1
        require(end > body_end, "Unterminated script closing tag")
        row.update({"body_end": body_end, "end": end, "body": self.source[row["body_start"]:body_end], "closing": self.source[body_end:end], "whole": self.source[row["start"]:end]})
        self.scripts.append(row)
        self.current = None


def script_by_id(scripts: list[dict], script_id: str) -> dict:
    matches = [row for row in scripts if row["attrs"].get("id") == script_id]
    require(len(matches) == 1, f"Script ID {script_id!r}: expected one match, found {len(matches)}")
    return matches[0]


def apply_operation(source: str, patch: dict, label: str) -> str:
    find = patch["find"]
    require(isinstance(find, str) and bool(find), label + ": empty/invalid find string")
    count = source.count(find)
    require(count == 1, f"{label}: find string must match exactly once; found {count}")
    operation = patch["operation"]
    if operation == "replace":
        replacement = patch["replace"]
    elif operation == "insert_before":
        replacement = patch["content"] + find
    elif operation == "insert_after":
        replacement = find + patch["content"]
    else:
        raise BuildError("Unsupported build operation: " + operation)
    require(isinstance(replacement, str), label + ": invalid replacement")
    return source.replace(find, replacement, 1)


def script_report(original: list[dict], final: list[dict], spec: dict, added_ids: set[str], core_body: str) -> dict:
    retained = [row for row in final if row["attrs"].get("id") not in added_ids]
    require(len(retained) == len(original), "Original script count/order changed")
    expected = {group["script_id"]: group for group in spec["script_patches"]}
    seen = set()
    rows = []
    json_count = 0
    data_count = 0
    core_count = 0
    for before, after in zip(original, retained):
        attrs = before["attrs"]
        script_id = attrs.get("id")
        script_type = attrs.get("type") or "classic"
        if attrs.get("src") == spec["core_module"]["source_url"]:
            require(after["attrs"].get("id") == spec["core_module"]["replacement_script_id"], "Core replacement ID mismatch")
            require(after["attrs"].get("type") == "module" and not after["attrs"].get("src"), "Core must become an inline module")
            require(after["body"] == core_body, "Inline core module differs from the checked source file")
            status = "external-core-replaced-locally"
            core_count += 1
        elif script_id in expected:
            group = expected[script_id]
            require(before["opening"] == after["opening"] and before["closing"] == after["closing"], "Presentation script wrapper changed: " + script_id)
            require(sha256(before["body"]) == group["source_sha256"], "Presentation source hash mismatch: " + script_id)
            require(sha256(after["body"]) == group["result_sha256"], "Presentation result hash mismatch: " + script_id)
            status = "approved-presentation-change"
            seen.add(script_id)
        else:
            require(before["whole"] == after["whole"], "Protected original script changed: " + str(script_id or attrs.get("src") or before["index"]))
            status = "byte-identical"
        is_data = script_type not in {"classic", "module", "text/javascript", "application/javascript"}
        if is_data:
            require(status == "byte-identical", "Original data payload was modified")
            data_count += 1
            if "json" in script_type.lower() or script_type == "importmap":
                json_count += 1
        rows.append({
            "originalIndex": before["index"], "finalIndex": after["index"], "id": script_id,
            "src": attrs.get("src"), "type": script_type, "status": status,
            "originalBodyBytes": len(before["body"].encode("utf-8")), "finalBodyBytes": len(after["body"].encode("utf-8")),
            "originalBodySha256": sha256(before["body"]), "finalBodySha256": sha256(after["body"]),
            "originalTagSha256": sha256(before["whole"]), "finalTagSha256": sha256(after["whole"]),
        })
    require(core_count == 1 and seen == set(expected), "Expected presentation/core changes were not all present")
    for script_id in added_ids:
        script_by_id(final, script_id)
    return {
        "originalCount": len(original), "finalCount": len(final), "addedCount": len(added_ids),
        "changedOriginalCount": len(expected) + 1, "unchangedOriginalCount": sum(row["status"] == "byte-identical" for row in rows),
        "protectedDataScriptCount": data_count, "protectedJsonScriptCount": json_count,
        "allOtherOriginalScriptsByteIdentical": True, "allOriginalDataPayloadsByteIdentical": True,
        "approvedChangedScriptIds": sorted(expected), "coreReplacedSource": spec["core_module"]["source_url"],
        "scripts": rows,
        "addedScripts": [{"id": row["attrs"].get("id"), "type": row["attrs"].get("type") or "classic", "bodySha256": sha256(row["body"]), "tagSha256": sha256(row["whole"])} for row in final if row["attrs"].get("id") in added_ids],
    }


def atomic_write(path: Path, content: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".release-", delete=False) as temporary:
        temporary.write(content)
        temp_path = Path(temporary.name)
    try:
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


def build(base_path: Path, outdir: Path) -> dict:
    directory = Path(__file__).resolve().parent
    names = ["presentation-patches.json", "app.module.js", "preferences.js", "locale.en.json", "locale.js", "controls.js", "controls.html", "release.css", "build_release.py"]
    inputs = {name: (directory / name).read_bytes() for name in names}
    source = {name: value.decode("utf-8") for name, value in inputs.items()}
    spec = load_json(source["presentation-patches.json"])
    require(isinstance(spec, dict) and spec.get("schema") == "MathScope.PublicReleasePresentationPatches/1", "Unsupported presentation patch schema")
    baseline_bytes = base_path.read_bytes()
    baseline = baseline_bytes.decode("utf-8")
    require(sha256(baseline_bytes) == spec["baseline_sha256"], "Baseline SHA-256 mismatch; review a new baseline and update the patch specification instead of forcing")
    require(sha256(inputs["app.module.js"]) == spec["core_module"]["release_sha256"], "CPU module differs from the reviewed release source")
    original_scripts = ScriptInventory(baseline).scripts
    catalog = load_json(source["locale.en.json"])
    require(isinstance(catalog, dict) and all(isinstance(key, str) and isinstance(value, str) for key, value in catalog.items()), "Locale catalog must map strings to strings")
    require(not re.search(r"<script\b", source["controls.html"], re.I), "Controls HTML must not contain additional scripts")
    require(not re.search(r"</style", source["release.css"], re.I), "Stylesheet contains an HTML style terminator")
    added_ids = {"ms-public-preferences", "ms-public-locale-catalog", "ms-public-locale-runtime", "ms-public-controls-runtime"}
    for script_id in added_ids | {spec["core_module"]["replacement_script_id"]}:
        require(not any(row["attrs"].get("id") == script_id for row in original_scripts), "Release script ID already exists: " + script_id)

    patches: list[dict] = []
    operations: list[dict] = []
    current = baseline

    def add(label: str, patch: dict) -> None:
        nonlocal current
        current = apply_operation(current, patch, label)
        patches.append(patch)
        operations.append({"id": label, "operation": patch["operation"], "findSha256": sha256(patch["find"]), "findOccurrences": 1})

    for group in spec["script_patches"]:
        body = script_by_id(original_scripts, group["script_id"])["body"]
        require(sha256(body) == group["source_sha256"], "Scoped source hash mismatch: " + group["script_id"])
        for patch in group["patches"]:
            require(patch.get("expected_occurrences") == 1, "Only unique literal patches are accepted")
            body = apply_operation(body, {"operation": "replace", "find": patch["find"], "replace": patch["replace"]}, patch["id"])
            add(patch["id"], {"operation": "replace", "find": patch["find"], "replace": patch["replace"]})
        require(sha256(body) == group["result_sha256"], "Scoped result hash mismatch: " + group["script_id"])
    for patch in spec["html_patches"]:
        require(patch.get("expected_occurrences") == 1, "Only unique literal HTML patches are accepted")
        add(patch["id"], {"operation": "replace", "find": patch["find"], "replace": patch["replace"]})

    anchors = spec["insertion_anchors"]
    add("early-preferences", {"operation": "insert_after", "find": anchors["preferences"], "content": '\n<script id="ms-public-preferences">' + inline_javascript(source["preferences.js"]) + '</script>\n'})
    add("public-release-styles", {"operation": "insert_before", "find": anchors["css"], "content": '<style id="ms-public-release-css">' + source["release.css"] + '</style>\n'})
    add("public-workspace-controls", {"operation": "insert_before", "find": anchors["controls"], "content": source["controls.html"] + '\n'})
    core_body = inline_javascript(source["app.module.js"])
    add("page-local-cpu-core-module", {"operation": "replace", "find": spec["core_module"]["find"], "replace": '<script type="module" id="' + spec["core_module"]["replacement_script_id"] + '">' + core_body + '</script>'})
    runtime = ('\n<script type="application/json" id="ms-public-locale-catalog">' + inline_catalog(catalog) + '</script>\n'
               + '<script id="ms-public-locale-runtime">' + inline_javascript(source["locale.js"]) + '</script>\n'
               + '<script id="ms-public-controls-runtime">' + inline_javascript(source["controls.js"]) + '</script>\n')
    add("localization-and-opt-in-ai", {"operation": "insert_before", "find": anchors["runtimes"], "content": runtime})

    final_scripts = ScriptInventory(current).scripts
    integrity = script_report(original_scripts, final_scripts, spec, added_ids, core_body)
    payload = {**spec["target"], "patch_summary": "Public research build: English default with Korean option, CPU presentation default, isolated optional AI workspace link, document language and description; preserve original research engines and evidence bytes.", "patches": patches}
    payload_bytes = encoded_json(payload)
    final_bytes = current.encode("utf-8")
    manifest = {
        "schema": "MathScope.PublicReleaseIntegrity/1", "target": spec["target"],
        "baseline": {"bytes": len(baseline_bytes), "sha256": sha256(baseline_bytes)},
        "inputs": {name: {"bytes": len(value), "sha256": sha256(value)} for name, value in inputs.items()},
        "outputs": {"websitepublisher-patch.json": {"bytes": len(payload_bytes), "sha256": sha256(payload_bytes)}, "v0.3.1.html": {"bytes": len(final_bytes), "sha256": sha256(final_bytes)}},
        "patchCount": len(patches), "operations": operations, "scriptIntegrity": integrity,
        "externalCoreAsset": {"url": spec["core_module"]["source_url"], "reviewedAssetSha256": spec["core_module"]["asset_sha256"], "modifiedOnCDN": False},
        "networkCalls": 0, "rawDocumentLanguageAndDescriptionIncluded": True, "platformSeoAndHomepagePromotionIncluded": False,
    }
    # Refuse to publish a mixed input snapshot if another editor changed files
    # while this build was running. The owner can simply rerun with current files.
    require(base_path.read_bytes() == baseline_bytes, "Baseline changed during build")
    for name, value in inputs.items():
        require((directory / name).read_bytes() == value, "Input changed during build; rerun: " + name)
    outdir.mkdir(parents=True, exist_ok=True)
    atomic_write(outdir / "websitepublisher-patch.json", payload_bytes)
    atomic_write(outdir / "v0.3.1.html", final_bytes)
    atomic_write(outdir / "integrity-manifest.json", encoded_json(manifest))
    return {"outdir": str(outdir.resolve()), "patchCount": len(patches), "payloadBytes": len(payload_bytes), "htmlBytes": len(final_bytes), "htmlSha256": sha256(final_bytes), "changedOriginalScripts": integrity["changedOriginalCount"], "unchangedOriginalScripts": integrity["unchangedOriginalCount"], "protectedDataScripts": integrity["protectedDataScriptCount"], "protectedJsonScripts": integrity["protectedJsonScriptCount"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", type=Path, required=True, help="Reviewed original v0.3.1 HTML snapshot")
    parser.add_argument("--outdir", type=Path, required=True, help="Directory for the patch, reconstructed HTML, and integrity manifest")
    args = parser.parse_args()
    try:
        result = build(args.base, args.outdir)
    except (BuildError, OSError, UnicodeError, ValueError) as error:
        print("Release build failed: " + str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
