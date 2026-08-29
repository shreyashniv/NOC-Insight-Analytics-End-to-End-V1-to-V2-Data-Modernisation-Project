"""Immutable CSV extraction with source-manifest evidence."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from ..config import sha256_file
from ..logging_config import utc_now


def extract_csv(path: str | Path, *, contract: dict[str, Any]) -> tuple[list[dict[str, str]], dict[str, Any]]:
    source = Path(path).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Input file does not exist: {source}")
    if source.stat().st_size == 0:
        raise ValueError(f"Input file is empty: {source}")

    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        if not columns or any(not column.strip() for column in columns):
            raise ValueError("Input CSV must contain a non-empty header row")
        if len(columns) != len(set(columns)):
            raise ValueError("Input CSV contains duplicate column names")
        rows = [dict(row) for row in reader]

    required = list(contract.get("source_required_fields", []))
    missing = sorted(set(required) - set(columns))
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {', '.join(missing)}")
    unexpected = sorted(set(columns) - set(required))
    if unexpected:
        raise ValueError(f"Input CSV contains unexpected columns not approved by this contract version: {', '.join(unexpected)}")
    if not rows:
        raise ValueError("Input CSV contains no data rows")

    manifest = {
        "artifact_type": "machine-generated-current-evidence",
        "source_name": source.name,
        "source_path_policy": "path intentionally omitted from portable evidence",
        "sha256": sha256_file(source),
        "size_bytes": source.stat().st_size,
        "row_count": len(rows),
        "column_count": len(columns),
        "columns": columns,
        "contract_id": contract.get("source_contract_id"),
        "contract_version": contract.get("source_contract_version"),
        "synthetic_data_only": bool(contract.get("synthetic_data_only", False)),
        "extracted_at_utc": utc_now(),
    }
    return rows, manifest
