import json

import pytest

from research.reports import generate_report


def test_reports_include_provenance_and_only_completed_results(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"dataset_revision": "abc123", "source_rows_processed": 10}))
    results = tmp_path / "results.json"
    results.write_text(json.dumps({"status": "complete", "experiment_id": "exp-1", "model_revision": "m1", "results": {"accuracy": 0.8}}))
    paths = generate_report(manifest, results, tmp_path / "out", ["json", "csv", "html"])
    content = json.loads((tmp_path / "out/report.json").read_text())
    assert content["provenance"]["dataset_revision"] == "abc123"
    assert content["provenance"]["experiment_id"] == "exp-1"
    assert len(content["provenance"]["configuration_sha256"]) == 64
    assert content["results"] == {"accuracy": 0.8}
    assert set(paths) == {"json", "csv", "html"}


def test_reports_reject_incomplete_results(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"dataset_revision": "abc123"}))
    results = tmp_path / "results.json"
    results.write_text(json.dumps({"status": "running"}))
    with pytest.raises(ValueError, match="complete"):
        generate_report(manifest, results, tmp_path / "out", ["json"])
