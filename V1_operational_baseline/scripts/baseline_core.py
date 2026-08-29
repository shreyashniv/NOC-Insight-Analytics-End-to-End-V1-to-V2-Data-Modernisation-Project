"""Deterministic implementation of the declared/reconstructed V1 baseline."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Mapping, Sequence


V1_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = V1_DIR.parent
DEFAULT_SOURCE = REPO_ROOT / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"
MANIFEST_PATH = V1_DIR / "BASELINE_MANIFEST.json"
SCHEMA_PATH = V1_DIR / "sql" / "schema" / "001_oltp_schema.sql"
REPORT_PATHS = (
    V1_DIR / "sql" / "reports" / "total_tickets.sql",
    V1_DIR / "sql" / "reports" / "tickets_by_priority.sql",
    V1_DIR / "sql" / "reports" / "tickets_by_region.sql",
    V1_DIR / "sql" / "reports" / "tickets_by_product.sql",
    V1_DIR / "sql" / "reports" / "region_priority_summary.sql",
)
SHARED_FIELDS = (
    "ticket_id",
    "region",
    "product_area",
    "priority",
    "downtime_minutes",
    "customers_affected",
)
TICKET_PATTERN = re.compile(r"^NOC-[0-9]{6}$")
ALLOWED_REGION = {"North", "South", "East", "West"}
ALLOWED_PRODUCT = {"Core Network", "Mobile", "Broadband", "Cloud"}
ALLOWED_PRIORITY = {"P1", "P2", "P3", "P4"}


class BaselineError(ValueError):
    """Raised when baseline identity, input, or evidence is invalid."""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_number(value: str, field: str, integer: bool = False) -> str:
    try:
        number = Decimal(value.strip())
    except InvalidOperation as exc:
        raise BaselineError(f"{field} must be numeric; received {value!r}") from exc
    if not number.is_finite() or number < 0:
        raise BaselineError(f"{field} must be a finite non-negative number")
    if integer and number != number.to_integral_value():
        raise BaselineError(f"{field} must be an integer")
    result = format(number, "f")
    if "." in result:
        result = result.rstrip("0").rstrip(".")
    return result or "0"


def validate_and_project(source: Path) -> list[dict[str, str]]:
    if not source.is_file():
        raise BaselineError(f"Source file not found: {source.name}")
    projected: list[dict[str, str]] = []
    seen: set[str] = set()
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [field for field in SHARED_FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise BaselineError(f"Source is missing V1 fields: {', '.join(missing)}")
        for line_number, raw in enumerate(reader, start=2):
            row = {field: (raw.get(field) or "").strip() for field in SHARED_FIELDS}
            ticket_id = row["ticket_id"]
            if not TICKET_PATTERN.fullmatch(ticket_id):
                raise BaselineError(f"Line {line_number}: invalid ticket_id")
            if ticket_id in seen:
                raise BaselineError(f"Line {line_number}: duplicate ticket_id {ticket_id}")
            seen.add(ticket_id)
            if row["region"] not in ALLOWED_REGION:
                raise BaselineError(f"Line {line_number}: invalid region")
            if row["product_area"] not in ALLOWED_PRODUCT:
                raise BaselineError(f"Line {line_number}: invalid product_area")
            if row["priority"] not in ALLOWED_PRIORITY:
                raise BaselineError(f"Line {line_number}: invalid priority")
            row["downtime_minutes"] = canonical_number(row["downtime_minutes"], "downtime_minutes")
            row["customers_affected"] = canonical_number(row["customers_affected"], "customers_affected", integer=True)
            projected.append(row)
    if not projected:
        raise BaselineError("Source contains no ticket rows")
    projected.sort(key=lambda item: item["ticket_id"])
    return projected


def connect_and_load(database: Path, rows: Sequence[Mapping[str, str]]) -> sqlite3.Connection:
    if database.exists():
        raise BaselineError(f"Refusing to overwrite existing database: {database.name}")
    database.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    try:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        connection.executemany(
            "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    row["ticket_id"], row["region"], row["product_area"],
                    row["priority"], float(row["downtime_minutes"]),
                    int(row["customers_affected"]),
                )
                for row in rows
            ],
        )
        connection.commit()
        return connection
    except Exception:
        connection.close()
        if database.exists():
            database.unlink()
        raise


def write_csv(path: Path, fieldnames: Sequence[str], rows: Iterable[Mapping[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_results(connection: sqlite3.Connection, output_dir: Path) -> dict[str, Path]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise BaselineError(f"Refusing to overwrite non-empty output directory: {output_dir.name}")
    output_dir.mkdir(parents=True, exist_ok=True)
    scalar_rows: list[dict[str, object]] = []
    grouped_rows: list[dict[str, object]] = []
    for query_path in REPORT_PATHS:
        cursor = connection.execute(query_path.read_text(encoding="utf-8"))
        columns = [item[0] for item in cursor.description]
        rows = [dict(zip(columns, item)) for item in cursor.fetchall()]
        (scalar_rows if query_path.name == "total_tickets.sql" else grouped_rows).extend(rows)
    metric_path = output_dir / "metric_results.csv"
    grouped_path = output_dir / "grouped_results.csv"
    fields = ("kpi_id", "dimension", "dimension_value", "value")
    write_csv(metric_path, fields, scalar_rows)
    write_csv(grouped_path, fields, grouped_rows)
    return {"metric_results": metric_path, "grouped_results": grouped_path}


def verify_frozen_identity(source: Path) -> dict[str, object]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    checks = {manifest["canonical_source"]["path"]: manifest["canonical_source"]["sha256"]}
    checks.update({item["path"]: item["sha256"] for item in manifest["frozen_files"]})
    actual_paths = {manifest["canonical_source"]["path"]: source}
    for item in manifest["frozen_files"]:
        actual_paths[item["path"]] = REPO_ROOT / item["path"]
    mismatches = [name for name, expected in checks.items() if not actual_paths[name].is_file() or sha256(actual_paths[name]) != expected]
    if mismatches:
        raise BaselineError("Frozen baseline identity mismatch: " + ", ".join(mismatches))
    return manifest


def verify_expected_results(generated: Mapping[str, Path]) -> None:
    for name, generated_path in generated.items():
        expected_path = V1_DIR / "expected_results" / f"{name}.csv"
        if generated_path.read_bytes() != expected_path.read_bytes():
            raise BaselineError(f"Generated {name} does not match frozen expected results")


def write_checksums(root: Path, paths: Sequence[Path]) -> Path:
    checksum_path = root / "SHA256SUMS"
    lines = [f"{sha256(path)}  {path.relative_to(root).as_posix()}" for path in sorted(paths)]
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return checksum_path


def run_baseline(source: Path, artifacts_root: Path) -> Path:
    frozen = verify_frozen_identity(source)
    rows = validate_and_project(source)
    identity = hashlib.sha256(
        (frozen["baseline_version"] + ":" + sha256(source) + ":" + sha256(MANIFEST_PATH)).encode("utf-8")
    ).hexdigest()
    run_id = "v1-" + identity[:16]
    run_dir = artifacts_root / run_id
    if run_dir.exists():
        raise BaselineError(f"Immutable run already exists: {run_id}")
    (run_dir / "data").mkdir(parents=True)
    (run_dir / "results").mkdir(parents=True)
    (run_dir / "logs").mkdir(parents=True)
    log_path = run_dir / "logs" / "v1_run.jsonl"

    def log(event: str, status: str, **details: object) -> None:
        record = {"timestamp_utc": utc_now(), "level": "INFO", "event": event, "status": status, "v1_run_id": run_id}
        record.update(details)
        with log_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    log("baseline_started", "RUNNING", source_sha256=sha256(source), row_count=len(rows))
    projection_path = run_dir / "data" / "tickets_projection.csv"
    write_csv(projection_path, SHARED_FIELDS, rows)
    database_path = run_dir / "data" / "baseline.sqlite3"
    connection = connect_and_load(database_path, rows)
    try:
        generated = export_results(connection, run_dir / "results")
    finally:
        connection.close()
    verify_expected_results(generated)
    evidence_files = [projection_path, database_path, *generated.values(), log_path]
    manifest_path = run_dir / "manifest.json"
    run_manifest = {
        "schema_version": "1.0.0",
        "artifact_type": "machine-generated-current-evidence",
        "v1_run_id": run_id,
        "status": "PASS",
        "baseline_status": "DECLARED_RECONSTRUCTED",
        "baseline_version": frozen["baseline_version"],
        "audited_source_snapshot_commit": frozen["audited_source_snapshot_commit"],
        "created_at_utc": utc_now(),
        "source": {"path": "shared/data/sample/canonical_ticket_snapshot.csv", "sha256": sha256(source), "row_count": len(rows)},
        "baseline_manifest_sha256": sha256(MANIFEST_PATH),
        "shared_fields": list(SHARED_FIELDS),
        "outputs": {path.relative_to(run_dir).as_posix(): sha256(path) for path in evidence_files if path != log_path},
        "limitations": ["Synthetic fixture", "No proof of historical production deployment", "Six-field analytical scope only"],
    }
    manifest_path.write_text(json.dumps(run_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    log("baseline_completed", "PASS", manifest="manifest.json")
    write_checksums(run_dir, [projection_path, database_path, *generated.values(), log_path, manifest_path])
    return run_dir
