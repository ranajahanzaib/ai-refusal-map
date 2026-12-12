# Reproducibility

The frontend and Python dependency lockfiles record package resolution. Ingestion resolves a dataset ref to a commit SHA, records seed/profile/limits/source counts and schema exclusions in a manifest, and stores checkpoints for resumption. Use an immutable revision and seed for reruns. Streaming shuffle is bounded-buffer deterministic, not a probability sample with known inclusion weights; do not use it as a design-weighted population estimate.

Future experiments should also record code commit, Python/Node runtime, OS/hardware, configuration hash, model/tokenizer revisions, split assignment, annotation version, artifact checksums and UTC execution time. A reproducible report must be generated from executed artifacts and never include unrun results.

## Generate a report

Generate JSON, CSV, and HTML summaries from an ingestion manifest:

```sh
make report MANIFEST=data/processed/<revision>/manifest.json OUTPUT=artifacts/reports
```

To include experiment results, pass `RESULTS=completed-results.json`. The input must declare `status` as `complete` or `completed`; incomplete runs are rejected. Include `experiment_id`, `model_revision`, `executed_at_utc`, `methods`, `results`, and `limitations` in that file to carry those details into the report. A SHA-256 configuration hash is calculated from the manifest and result input. Reports without results clearly state that no experiment findings were supplied.
