"""Atomic file publication and evidence writers."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Iterable

from ..config import sha256_file
from .transform import CURATED_FIELDS
from .validate import ValidationReport


def atomic_write_text(path: str | Path, content: str) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=target.parent, delete=False) as handle:
        handle.write(content)
        temporary = Path(handle.name)
    os.replace(temporary, target)
    return target


def atomic_write_json(path: str | Path, value: Any) -> Path:
    return atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True, default=str) + "\n")


def atomic_write_csv(path: str | Path, rows: Iterable[dict[str, Any]], fieldnames: list[str]) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=target.parent, delete=False) as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
        temporary = Path(handle.name)
    os.replace(temporary, target)
    return target


def write_curated(path: str | Path, rows: list[dict[str, Any]]) -> Path:
    return atomic_write_csv(path, rows, CURATED_FIELDS)


def write_quarantine(path: str | Path, rows: list[dict[str, Any]]) -> Path:
    fields = ["ticket_id", "source_row_number", "rule_id", "reason", "v2_run_id"]
    return atomic_write_csv(path, rows, fields)


def write_dq_evidence(directory: str | Path, report: ValidationReport) -> list[Path]:
    root = Path(directory)
    results_path = atomic_write_json(root / "dq_results.json", [result.to_dict() for result in report.results])
    summary_path = atomic_write_json(root / "dq_summary.json", report.summary())
    csv_path = atomic_write_csv(
        root / "dq_summary.csv",
        [result.to_dict() | {"safe_sample_ids": "|".join(result.safe_sample_ids)} for result in report.results],
        [
            "rule_id", "rule_version", "dataset", "severity", "expected", "observed",
            "status", "failure_count", "safe_sample_ids", "duration_ms",
        ],
    )
    return [results_path, summary_path, csv_path]


def write_metrics(directory: str | Path, metrics: dict[str, Any]) -> list[Path]:
    root = Path(directory)
    json_path = atomic_write_json(root / "curated_metrics.json", metrics)
    scalar_rows = [
        {"metric_id": key, "value": value, "metric_version": metrics.get("metric_version", "2.0.0")}
        for key, value in metrics.items()
        if not isinstance(value, dict) and key != "metric_version"
    ]
    csv_path = atomic_write_csv(root / "curated_metrics.csv", scalar_rows, ["metric_id", "value", "metric_version"])
    group_rows: list[dict[str, Any]] = []
    for group_name, values in metrics.items():
        if isinstance(values, dict):
            for label, count in values.items():
                group_rows.append({"group": group_name, "label": label, "count": count})
    groups_path = atomic_write_csv(root / "grouped_metrics.csv", group_rows, ["group", "label", "count"])
    return [json_path, csv_path, groups_path]


def output_manifest(root: str | Path) -> dict[str, Any]:
    base = Path(root)
    files: list[dict[str, Any]] = []
    for path in sorted(item for item in base.rglob("*") if item.is_file() and item.name != "release_manifest.json"):
        files.append({
            "path": path.relative_to(base).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        })
    return {"artifact_type": "machine-generated-current-evidence", "file_count": len(files), "files": files}

