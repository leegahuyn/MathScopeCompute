#!/usr/bin/env python3
"""Verify a saved public HTML response against the reviewed baseline and build.

This command is offline. It does not publish, fetch a page, execute JavaScript,
or certify a computation. Save an HTTP response and its retrieval metadata
separately, then run:

    python web/public-release/verify_publication.py --base baseline.html \
        --published public.html --builddir build --out publication-integrity.json

An optional --fetch-metadata JSON file must contain the response's sha256 and
bytes. The full original/reconstructed/public HTML is never copied to the report.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

import build_release as build


SCRIPT_ASSETS = {
    "ms-public-core-app": "app.module.js",
    "ms-public-preferences": "preferences.js",
    "ms-public-locale-runtime": "locale.js",
    "ms-public-controls-runtime": "controls.js",
}
ADDED_IDS = {"ms-public-preferences", "ms-public-locale-catalog", "ms-public-locale-runtime", "ms-public-controls-runtime"}


def stylesheet(source: str) -> str:
    matches = re.findall(r'<style id="ms-public-release-css">([\s\S]*?)</style>', source)
    build.require(len(matches) == 1, "Expected exactly one public-release stylesheet")
    return matches[0]


class PageMetadata(HTMLParser):
    def __init__(self, source: str):
        super().__init__()
        self.values = {"htmlLanguage": None, "title": "", "canonicalHrefs": [], "descriptions": [], "robots": [], "contentLanguages": []}
        self.in_title = False
        self.feed(source[:source.index("</head>") + 7])

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "html":
            self.values["htmlLanguage"] = values.get("lang")
        elif tag == "title":
            self.in_title = True
        elif tag == "link" and values.get("rel") == "canonical":
            self.values["canonicalHrefs"].append(values.get("href"))
        elif tag == "meta" and values.get("name") == "description":
            self.values["descriptions"].append(values.get("content"))
        elif tag == "meta" and values.get("name") == "robots":
            self.values["robots"].append(values.get("content"))
        elif tag == "meta" and values.get("http-equiv") == "content-language":
            self.values["contentLanguages"].append(values.get("content"))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.values["title"] += data


def verify(base_path: Path, published_path: Path, builddir: Path, metadata_path: Path | None, canonical_url: str | None = None) -> dict:
    directory = Path(__file__).resolve().parent
    baseline_bytes = base_path.read_bytes()
    published_bytes = published_path.read_bytes()
    expected_bytes = (builddir / "v0.3.1.html").read_bytes()
    baseline, published, expected = (value.decode("utf-8") for value in (baseline_bytes, published_bytes, expected_bytes))
    manifest = build.load_json((builddir / "integrity-manifest.json").read_text())
    build.require(build.sha256(baseline_bytes) == manifest["baseline"]["sha256"], "Baseline differs from the build manifest")
    build.require(build.sha256(expected_bytes) == manifest["outputs"]["v0.3.1.html"]["sha256"], "Reconstructed HTML differs from the build manifest")
    spec = build.load_json((directory / "presentation-patches.json").read_text())
    build.require(build.sha256(baseline_bytes) == spec["baseline_sha256"], "Unreviewed baseline")
    inputs = {name: (directory / name).read_bytes() for name in manifest["inputs"]}
    current_inputs = {name: build.sha256(value) == manifest["inputs"][name]["sha256"] for name, value in inputs.items()}
    build.require(all(current_inputs.values()), "Build inputs changed; rebuild before verifying publication")

    original_scripts = build.ScriptInventory(baseline).scripts
    public_scripts = build.ScriptInventory(published).scripts
    expected_scripts = build.ScriptInventory(expected).scripts
    core = build.script_by_id(expected_scripts, "ms-public-core-app")["body"]
    integrity = build.script_report(original_scripts, public_scripts, spec, ADDED_IDS, core)
    assets = {}
    for script_id, filename in SCRIPT_ASSETS.items():
        row = build.script_by_id(public_scripts, script_id)
        expected_row = build.script_by_id(expected_scripts, script_id)
        checked_body = build.inline_javascript(inputs[filename].decode("utf-8"))
        build.require(row["body"] == checked_body, "Published script differs from source: " + filename)
        build.require(row["opening"] == expected_row["opening"] and row["closing"] == expected_row["closing"], "Published runtime wrapper differs: " + script_id)
        assets[filename] = {"sourceSha256": build.sha256(inputs[filename]), "publishedBodySha256": build.sha256(row["body"]), "publishedBodyMatchesEscapedSource": True, "wrapperMatchesBuild": True}

    catalog = build.load_json(inputs["locale.en.json"].decode("utf-8"))
    public_catalog = build.script_by_id(public_scripts, "ms-public-locale-catalog")
    expected_catalog = build.script_by_id(expected_scripts, "ms-public-locale-catalog")
    build.require(build.load_json(public_catalog["body"]) == catalog, "Published catalog values differ from source")
    build.require(public_catalog["opening"] == expected_catalog["opening"] and public_catalog["closing"] == expected_catalog["closing"], "Catalog wrapper differs")
    assets["locale.en.json"] = {"sourceSha256": build.sha256(inputs["locale.en.json"]), "publishedBodySha256": build.sha256(public_catalog["body"]), "entries": len(catalog), "parsedValuesExactlyMatch": True, "rawSerializationMatchesBuild": public_catalog["body"] == expected_catalog["body"]}
    css = inputs["release.css"].decode("utf-8")
    public_css = stylesheet(published)
    build.require(public_css in {css, "\n" + css}, "Published stylesheet differs from source")
    assets["release.css"] = {"sourceSha256": build.sha256(inputs["release.css"]), "publishedBodySha256": build.sha256(public_css), "publishedBodyMatchesSourceAfterOptionalLeadingNewline": True, "publisherAddedLeadingNewline": public_css == "\n" + css}
    controls = inputs["controls.html"].decode("utf-8")
    build.require(published.count(controls) == 1, "Published controls HTML differs or is duplicated")
    assets["controls.html"] = {"sourceSha256": build.sha256(inputs["controls.html"]), "exactPublishedOccurrences": 1}
    html_patches = [{"id": patch["id"], "expectedReplacementOccurrences": published.count(patch["replace"])} for patch in spec["html_patches"]]
    for patch in html_patches:
        # The platform manages its own generated metadata and currently strips
        # the raw description tag; report that discrepancy instead of hiding it.
        if patch["id"] != "public-release-description":
            build.require(patch["expectedReplacementOccurrences"] == 1, "Published HTML presentation patch differs: " + patch["id"])

    # Diagnostic only: model known publisher formatting without weakening any
    # protected-script check above or modifying the reconstructed output file.
    normalized = expected
    normalizations = []
    if public_catalog["body"] != expected_catalog["body"]:
        normalized = normalized.replace(expected_catalog["whole"], public_catalog["whole"], 1)
        normalizations.append("Equivalent JSON Unicode/HTML-character serialization in the new locale catalog; parsed keys and values are identical.")
    if public_css == "\n" + css:
        normalized = normalized.replace('<style id="ms-public-release-css">', '<style id="ms-public-release-css">\n', 1)
        normalizations.append("One leading newline inside the new public-release style element.")
    footer = "<!-- WPE-DEBUG path=api slug=v0.3.1.html -->"
    normalized_scripts = build.ScriptInventory(normalized).scripts
    first_runtime = build.script_by_id(normalized_scripts, "ms-public-locale-catalog")
    last_runtime = build.script_by_id(normalized_scripts, "ms-public-controls-runtime")
    if normalized.count(footer) == 1 and published.count(footer) == 1 and first_runtime["start"] > normalized.index(footer) and public_catalog["start"] < published.index(footer):
        start, end = first_runtime["start"] - 1, last_runtime["end"] + 1
        block = normalized[start:end]
        build.require(block.startswith("\n<script") and block.endswith("</script>\n"), "Unexpected runtime-block boundary")
        normalized = normalized[:start] + normalized[end:]
        normalized = normalized.replace(footer, block[1:] + "\n" + footer, 1)
        normalizations.append("WebsitePublisher appends its existing loader/pageview footer after the new locale and controls runtime block.")

    fetch_metadata = None
    if metadata_path:
        fetch_metadata = build.load_json(metadata_path.read_text())
        build.require(fetch_metadata["sha256"] == build.sha256(published_bytes) and fetch_metadata["bytes"] == len(published_bytes), "Retrieval metadata does not describe this HTML snapshot")
        project = f'https://project{spec["target"]["project_id"]}.websitepublisher.ai/'
        canonical = canonical_url or project + spec["target"]["slug"]
        build.require(canonical in {project, project + spec["target"]["slug"]}, "Canonical URL must be this project's root or release page")
        build.require(fetch_metadata.get("status") == 200 and fetch_metadata.get("finalUrl") == canonical, "HTTP response was not the canonical release page")
    changed = [row for row in integrity["scripts"] if row["status"] != "byte-identical"]
    protected_data = [row for row in integrity["scripts"] if row["type"] not in {"classic", "module", "text/javascript", "application/javascript"}]
    public_metadata = PageMetadata(published).values
    expected_metadata = PageMetadata(expected).values
    return {
        "schema": "MathScope.PublicationIntegrity/1",
        "scope": "Inline code/data, script references, and release assets in a saved public HTTP response. Remote src resources are not fetched. This is not a runtime, provider-completion, mathematical-validity, or whole-page-byte-equality claim.",
        "sourceIntegrityPass": True,
        "retrieval": fetch_metadata,
        "baseline": {"bytes": len(baseline_bytes), "sha256": build.sha256(baseline_bytes), "websitePublisherBaseVersionHash": spec["target"]["base_version_hash"]},
        "publishedSnapshot": {"bytes": len(published_bytes), "sha256": build.sha256(published_bytes)},
        "rawDocumentMetadata": public_metadata,
        "documentPresentationChecks": {"rawLanguageMatchesRecipe": public_metadata["htmlLanguage"] == expected_metadata["htmlLanguage"], "descriptionMatchesRecipe": public_metadata["descriptions"] == expected_metadata["descriptions"], "expectedDescriptions": expected_metadata["descriptions"]},
        "htmlPresentationPatches": html_patches,
        "offlineBuild": {"htmlSha256": build.sha256(expected_bytes), "patchCount": manifest["patchCount"], "allCurrentInputHashesMatchBuild": True},
        "scriptIntegrity": {key: value for key, value in integrity.items() if key not in {"scripts", "addedScripts"}},
        "checkedOriginalScriptRecordDigestSha256": build.sha256(build.encoded_json(integrity["scripts"])),
        "approvedChangedOriginalScripts": [{key: row[key] for key in ("originalIndex", "id", "src", "status", "originalBodySha256", "finalBodySha256")} for row in changed],
        "protectedDataScripts": [{"originalIndex": row["originalIndex"], "id": row["id"], "type": row["type"], "bodyBytes": row["originalBodyBytes"], "bodySha256": row["originalBodySha256"], "entireScriptTagByteIdentical": True} for row in protected_data],
        "releaseAssets": assets,
        "formattingDiagnostics": {"rawHtmlMatchesOfflineReconstruction": published_bytes == expected_bytes, "observedPublisherNormalizations": normalizations, "reconstructionEqualsSnapshotAfterListedNormalizations": normalized == published},
        "largeHtmlIncludedInReport": False,
        "networkCallsByVerifier": 0,
        "remoteScriptResourcesFetchedByVerifier": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--published", type=Path, required=True)
    parser.add_argument("--builddir", type=Path, required=True)
    parser.add_argument("--fetch-metadata", type=Path)
    parser.add_argument("--canonical-url", help="Expected canonical root or named release URL after homepage promotion")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = verify(args.base, args.published, args.builddir, args.fetch_metadata, args.canonical_url)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        build.atomic_write(args.out, build.encoded_json(report))
    except (build.BuildError, OSError, UnicodeError, ValueError, KeyError) as error:
        print("Publication verification failed: " + str(error), file=sys.stderr)
        return 2
    print(json.dumps({"report": str(args.out), "sourceIntegrityPass": report["sourceIntegrityPass"], "originalScripts": report["scriptIntegrity"]["originalCount"], "unchangedOriginalScripts": report["scriptIntegrity"]["unchangedOriginalCount"], "protectedDataScripts": len(report["protectedDataScripts"]), "catalogEntries": report["releaseAssets"]["locale.en.json"]["entries"], "formattingDiagnostics": report["formattingDiagnostics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
