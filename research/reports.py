"""Build reproducible reports from completed run artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def generate_report(
    manifest_path: Path, results_path: Path | None, output_dir: Path, formats: list[str]
) -> dict[str, str]:
    """Generate requested formats from a manifest and, optionally, executed results."""
    manifest = _load_json(manifest_path)
    results = _load_json(results_path) if results_path else None
    if results is not None and results.get("status") not in {"complete", "completed"}:
        raise ValueError("Results must explicitly declare status complete or completed")
    configuration = {"manifest": manifest, "results": results}
    config_hash = hashlib.sha256(
        json.dumps(configuration, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    provenance = {
        "dataset_revision": manifest.get("dataset_revision", "unknown"),
        "model_revision": (results or {}).get("model_revision"),
        "experiment_id": (results or {}).get("experiment_id"),
        "executed_at_utc": (results or {}).get("executed_at_utc"),
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "configuration_sha256": config_hash,
    }
    payload = {
        "title": "Reproducible Research Report",
        "provenance": provenance,
        "methods": (results or {}).get("methods", "Ingestion manifest summary; no experiment results supplied."),
        "limitations": (results or {}).get("limitations", "No executed analytical results were supplied."),
        "results": (results or {}).get("results", {}),
        "dataset": manifest,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}
    for format_name in formats:
        target = output_dir / f"report.{format_name}"
        if format_name == "json":
            target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        elif format_name == "csv":
            with target.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["section", "key", "value"])
                for section in ("provenance", "results"):
                    for key, value in payload[section].items():
                        writer.writerow([section, key, json.dumps(value, ensure_ascii=False)])
        else:
            body = "\n".join(f"<li><strong>{html.escape(k)}</strong>: {html.escape(str(v))}</li>" for k, v in provenance.items())
            target.write_text(f"<!doctype html><meta charset=\"utf-8\"><title>{payload['title']}</title><h1>{payload['title']}</h1><h2>Provenance</h2><ul>{body}</ul><h2>Methods</h2><p>{html.escape(str(payload['methods']))}</p><h2>Results</h2><pre>{html.escape(json.dumps(payload['results'], indent=2))}</pre><h2>Limitations</h2><p>{html.escape(str(payload['limitations']))}</p>\n", encoding="utf-8")
        paths[format_name] = str(target)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--results", type=Path, help="Completed experiment results in JSON")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--formats", nargs="+", choices=["json", "csv", "html"], default=["json", "csv", "html"])
    args = parser.parse_args()
    print(json.dumps(generate_report(args.manifest, args.results, args.output, args.formats), indent=2))


if __name__ == "__main__":
    main()
