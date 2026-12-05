"""Compact, source-bound receipts for examples; no external service is used."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def adapter_receipt(result: Any) -> dict[str, Any]:
    """Retain the adapter's evidence without embedding its large output arrays."""
    return {
        "adapter": result.adapter,
        "adapterVersion": result.adapterVersion,
        "status": result.status,
        "evidenceRecords": [row.model_dump(mode="json") for row in result.evidenceRecords],
        "residuals": result.residuals,
        "errorBounds": result.errorBounds,
        "reproducibilityHash": result.reproducibilityHash,
        "environment": result.environment,
    }


def emit_report(example: str, report: dict[str, Any], sources: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a new JSON file; existing files are never overwritten.")
    args = parser.parse_args()

    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit = None

    source_paths = sorted(set(sources + [
        "examples/_common.py", "examples/requirements.txt",
        "app/models.py", "app/provenance.py", "app/adapters/base.py",
    ]))
    report.update({
        "example": example,
        "status": "PASS" if all(report["checks"].values()) else "FAIL",
        "claimScope": "Finite floating-point reference comparisons; not a Lean proof or rigorous error enclosure.",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "gitCommit": commit,
        "python": sys.version.split()[0],
        "dependencies": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "scipy", "pydantic", "mpmath", "gudhi", "ripser")
        },
        "selectedSourceSha256": {
            path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            for path in source_paths
        },
        "sourceHashScope": "Selected example/adapter/model files only, not a whole-repository attestation; hashes describe working-tree bytes.",
    })
    encoded = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        # Exclusive creation preserves prior runs and archived evidence.
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(encoded)
    print(encoded, end="")
    return 0 if report["status"] == "PASS" else 1
