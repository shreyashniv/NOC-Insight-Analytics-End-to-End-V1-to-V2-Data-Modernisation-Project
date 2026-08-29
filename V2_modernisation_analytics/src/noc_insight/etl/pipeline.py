"""Fail-closed orchestration for one reproducible V2 evidence run."""

from __future__ import annotations

from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
from time import perf_counter
from typing import Any

from ..config import load_json_yaml, load_settings, sha256_file, stable_json_hash
from ..logging_config import JsonlEventLogger, utc_now
from ..metrics import calculate_metrics
from ..warehouse.migrate import apply_migrations, load_warehouse
from .extract import extract_csv
from .load import atomic_write_json, atomic_write_text, output_manifest, write_curated, write_dq_evidence, write_metrics, write_quarantine
from .transform import transform_rows
from .validate import DQResult, validate_rows


RUN_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,79}$")


class PipelineValidationError(RuntimeError):
    """Raised when a fail-closed validation gate prevents publication."""


def default_run_id() -> str:
    return datetime.now(UTC).strftime("v2-%Y%m%dT%H%M%SZ")


def _checksum_file(root: Path) -> Path:
    lines: list[str] = []
    for path in sorted(item for item in root.rglob("*") if item.is_file() and item.name != "SHA256SUMS"):
        lines.append(f"{sha256_file(path)}  {path.relative_to(root).as_posix()}")
    return atomic_write_text(root / "SHA256SUMS", "\n".join(lines) + "\n")


def _safe_failure_message(exc: BaseException) -> str:
    message = str(exc).replace("\r", " ").replace("\n", " ")
    message = re.sub(r"(?i)(password|secret|token|credential)\s*[=:]\s*\S+", r"\1=[REDACTED]", message)
    return message[:500]


def _pipeline_rule(rule_id: str, severity: str, expected: str, observed: str, *, status: str = "PASS", failures: int = 0) -> DQResult:
    return DQResult(
        rule_id=rule_id, rule_version="2.0.0", dataset="pipeline_evidence", severity=severity,
        expected=expected, observed=observed, status=status, failure_count=failures,
        safe_sample_ids=[], duration_ms=0,
    )


def run_pipeline(*, settings_path: str | Path, input_path: str | Path, output_root: str | Path, run_id: str | None = None, comparison_summary: str | Path | None = None) -> dict[str, Any]:
    """Execute a complete V2 run and atomically publish its evidence directory."""

    selected_run_id = run_id or default_run_id()
    if not RUN_ID_PATTERN.fullmatch(selected_run_id):
        raise ValueError("run_id must contain only letters, numbers, dot, underscore or hyphen")

    root = Path(output_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    final_dir = root / selected_run_id
    failed_dir = root / f"{selected_run_id}-failed"
    temp_dir = root / f".{selected_run_id}.tmp"
    for candidate in (final_dir, failed_dir, temp_dir):
        if candidate.exists():
            raise FileExistsError(f"Run output already exists and will not be overwritten: {candidate}")
    temp_dir.mkdir(parents=False)

    started_at = utc_now()
    started_clock = perf_counter()
    logger = JsonlEventLogger(temp_dir / "evidence" / "etl_events.jsonl", run_id=selected_run_id, component="v2-pipeline")
    logger.emit("pipeline_started", status="STARTED", environment="local-reference")

    try:
        settings = load_settings(settings_path)
        contract = load_json_yaml(settings.contract_file)
        rules = load_json_yaml(settings.rules_file)
        if not rules.get("rules"):
            raise ValueError("Configured data-quality rule catalogue is empty")
        if not contract.get("synthetic_data_only") or not settings.synthetic_data_only:
            raise ValueError("This reference release accepts only explicitly synthetic input")

        rows, source_manifest = extract_csv(input_path, contract=contract)
        source_manifest.update({"v2_run_id": selected_run_id, "ruleset_id": rules.get("ruleset_id"), "ruleset_version": rules.get("version")})
        atomic_write_json(temp_dir / "evidence" / "source_manifest.json", source_manifest)
        logger.emit("source_extracted", status="PASS", row_count=len(rows), source_sha256=source_manifest["sha256"])

        curated, rejected = transform_rows(rows, run_id=selected_run_id)
        write_quarantine(temp_dir / "data" / "quarantine" / "rejected_records.csv", rejected)
        logger.emit("rows_transformed", status="PASS" if not rejected else "FAIL", input_rows=len(rows), accepted_rows=len(curated), rejected_rows=len(rejected))

        report = validate_rows(curated, rejected, source_rows=len(rows), contract=contract)
        report.results[0:0] = [
            _pipeline_rule("ING-001", "BLOCKER", "Source exists, is non-empty and parses completely", f"parsed_rows={len(rows)}"),
            _pipeline_rule("ING-002", "BLOCKER", "Source manifest contains hash, schema and population", f"sha256={source_manifest['sha256']}; rows={source_manifest['row_count']}; columns={source_manifest['column_count']}"),
            _pipeline_rule("CON-002", "BLOCKER", "Source contains no unexpected columns", "unexpected_columns=0"),
        ]
        write_dq_evidence(temp_dir / "evidence", report)
        atomic_write_json(temp_dir / "evidence" / "row_reconciliation.json", {
            "artifact_type": "machine-generated-current-evidence", "v2_run_id": selected_run_id,
            "source_rows": len(rows), "accepted_rows": len(curated), "rejected_rows": len(rejected),
            "difference": len(rows) - len(curated) - len(rejected),
            "overall_status": "PASS" if len(rows) == len(curated) + len(rejected) else "FAIL",
        })
        logger.emit("row_quality_completed", status="PASS" if report.passed else "FAIL", rule_count=len(report.results), blocker_count=report.blocker_count, scope="pre_warehouse")
        if not report.passed or (settings.fail_on_rejected_rows and rejected):
            raise PipelineValidationError("Data-quality gates failed; curated and warehouse publication were withheld")

        curated_path = write_curated(temp_dir / "data" / "curated_tickets.csv", curated)
        metrics = calculate_metrics(curated)
        write_metrics(temp_dir / "evidence", metrics)
        logger.emit("curated_published", status="PASS", row_count=len(curated), output_sha256=sha256_file(curated_path))

        warehouse_validation: dict[str, Any] = {"overall_status": "NOT_APPLICABLE", "reason": "warehouse disabled"}
        if settings.build_warehouse:
            database_path = temp_dir / "warehouse" / settings.warehouse_database_name
            migrations = apply_migrations(database_path, settings.project_root / "sql" / "migrations")
            warehouse_validation = load_warehouse(database_path, curated, run_id=selected_run_id)
            warehouse_validation["migrations_applied_in_this_run"] = migrations
            atomic_write_json(temp_dir / "evidence" / "warehouse_validation.json", warehouse_validation)
            fk_failures = int(warehouse_validation.get("foreign_key_violation_count", 0))
            reconciliation_failed = int(warehouse_validation.get("fact_rows", -1)) != len(curated) or int(warehouse_validation.get("distinct_ticket_ids", -1)) != len(curated)
            report.results.extend([
                _pipeline_rule("REF-001", "BLOCKER", "All warehouse foreign keys resolve", f"foreign_key_violations={fk_failures}", status="PASS" if fk_failures == 0 else "FAIL", failures=fk_failures),
                _pipeline_rule("REC-001", "BLOCKER", "Curated rows, fact rows and distinct ticket IDs reconcile", f"curated={len(curated)}; facts={warehouse_validation.get('fact_rows')}; distinct={warehouse_validation.get('distinct_ticket_ids')}", status="FAIL" if reconciliation_failed else "PASS", failures=1 if reconciliation_failed else 0),
            ])
            write_dq_evidence(temp_dir / "evidence", report)
            logger.emit("warehouse_validated", status=warehouse_validation["overall_status"], fact_rows=warehouse_validation["fact_rows"], foreign_key_violation_count=warehouse_validation["foreign_key_violation_count"])
            if warehouse_validation["overall_status"] != "PASS":
                raise PipelineValidationError("Warehouse validation failed; run publication was withheld")

        configured_rule_ids = {str(item.get("rule_id")) for item in rules.get("rules", [])}
        executed_rule_ids = {result.rule_id for result in report.results}
        if configured_rule_ids != executed_rule_ids:
            missing_rules = sorted(configured_rule_ids - executed_rule_ids)
            undocumented_rules = sorted(executed_rule_ids - configured_rule_ids)
            raise PipelineValidationError(f"DQ catalogue/execution mismatch; missing={missing_rules}; undocumented={undocumented_rules}")
        logger.emit("data_quality_completed", status="PASS" if report.passed else "FAIL", rule_count=len(report.results), blocker_count=report.blocker_count, scope="final")

        dashboard_result: dict[str, Any] = {"overall_status": "NOT_APPLICABLE", "reason": "dashboard disabled"}
        if settings.build_dashboard:
            from ..dashboard import build_dashboard

            comparison_value: dict[str, Any] | None = None
            if comparison_summary and Path(comparison_summary).is_file():
                comparison_value = json.loads(Path(comparison_summary).read_text(encoding="utf-8"))
            dashboard_result = build_dashboard(
                curated_path,
                temp_dir / "dashboard",
                run_manifest={"v2_run_id": selected_run_id, "overall_status": "PASS", "source": source_manifest, "data_quality": report.summary()},
                comparison_summary=comparison_value,
            )
            logger.emit("dashboard_built", status=dashboard_result.get("overall_status", "PASS"), page_count=dashboard_result.get("page_count", 0), visual_count=dashboard_result.get("visual_count", 0))

        manifest = {
            "artifact_type": "machine-generated-current-evidence", "schema_version": "2.0.0",
            "run_id": selected_run_id, "v2_run_id": selected_run_id, "overall_status": "PASS",
            "started_at_utc": started_at, "finished_at_utc": utc_now(),
            "duration_seconds": round(perf_counter() - started_clock, 6),
            "project": {"name": settings.project_name, "version": settings.version, "environment": settings.environment},
            "synthetic_data_only": True, "source": source_manifest,
            "input": {"sha256": source_manifest["sha256"], "row_count": source_manifest["row_count"], "contract_id": source_manifest["contract_id"], "contract_version": source_manifest["contract_version"]},
            "rows": {"source": len(rows), "accepted": len(curated), "rejected": len(rejected)},
            "configuration": {"settings_sha256": sha256_file(settings.source_path), "contract_sha256": sha256_file(settings.contract_file), "rules_sha256": sha256_file(settings.rules_file), "effective_hash": stable_json_hash({"contract": contract, "rules": rules}), "executed_rule_ids": sorted(executed_rule_ids)},
            "data_quality": report.summary(),
            "outputs": {"curated_csv": "data/curated_tickets.csv", "curated_sha256": sha256_file(curated_path), "curated_contract_id": contract.get("contract_id"), "curated_contract_version": contract.get("version"), "curated_field_count": len(contract.get("output_fields", [])), "warehouse_status": warehouse_validation.get("overall_status"), "dashboard_status": dashboard_result.get("overall_status", "PASS")},
            "truth_statement": "This run uses the bundled deterministic synthetic fixture and is not production telemetry."
        }
        atomic_write_json(temp_dir / "run_manifest.json", manifest)
        atomic_write_json(temp_dir / "manifest.json", manifest)
        logger.emit("pipeline_completed", status="PASS", accepted_rows=len(curated), rejected_rows=len(rejected))
        atomic_write_json(temp_dir / "release_manifest.json", output_manifest(temp_dir))
        _checksum_file(temp_dir)
        os.replace(temp_dir, final_dir)
        return manifest | {"run_directory": str(final_dir)}
    except Exception as exc:
        logger.emit("pipeline_failed", severity="ERROR", status="FAIL", error_type=type(exc).__name__, message=_safe_failure_message(exc))
        failure = {"artifact_type": "machine-generated-current-evidence", "run_id": selected_run_id, "v2_run_id": selected_run_id, "overall_status": "FAIL", "started_at_utc": started_at, "finished_at_utc": utc_now(), "duration_seconds": round(perf_counter() - started_clock, 6), "error_type": type(exc).__name__, "message": _safe_failure_message(exc), "publication_withheld": True}
        atomic_write_json(temp_dir / "failure_manifest.json", failure)
        _checksum_file(temp_dir)
        os.replace(temp_dir, failed_dir)
        raise
