"""Independent, dependency-free V1-to-V2 evidence comparison engine."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from parity_rules import (
    build_rule_summary,
    evaluate_par001,
    evaluate_par002,
    evaluate_par003,
    evaluate_par004,
    evaluate_par007,
    evaluate_par008,
    evaluate_par009,
    evaluate_par010,
)


COMPARISON_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = COMPARISON_DIR.parent
DEFAULT_CONFIG = COMPARISON_DIR / "config" / "parity.yaml"
DEFAULT_APPROVALS = COMPARISON_DIR / "config" / "approved_differences.json"
DEFAULT_MAPPING_DIR = REPO_ROOT / "docs" / "v1-v2"


class ComparisonError(ValueError):
    """Raised when evidence identity or comparison inputs are invalid."""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ComparisonError(f"Invalid JSON-compatible configuration: {path.name}") from exc
    if not isinstance(value, dict):
        raise ComparisonError(f"Expected an object in {path.name}")
    return value


def load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise ComparisonError(f"CSV not found: {path.name}")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = [{key: (value or "").strip() for key, value in row.items()} for row in reader]
    return fields, rows


def write_csv(path: Path, fields: Sequence[str], rows: Iterable[Mapping[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def find_manifest(run_dir: Path) -> Path:
    for name in ("manifest.json", "run_manifest.json"):
        candidate = run_dir / name
        if candidate.is_file():
            return candidate
    raise ComparisonError(f"Completed run manifest not found in {run_dir.name}")


def find_rows(run_dir: Path, version: str, explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.resolve()
    candidates = (
        ("data/tickets_projection.csv", "results/tickets_projection.csv")
        if version == "v1"
        else ("data/curated_tickets.csv", "data/tickets_curated.csv", "data/curated/tickets_curated.csv", "results/curated_tickets.csv")
    )
    for relative in candidates:
        candidate = run_dir / relative
        if candidate.is_file():
            return candidate
    raise ComparisonError(f"{version.upper()} ticket-row export not found; use --{version}-rows")


def manifest_run_id(manifest: Mapping[str, object], version: str) -> str:
    for key in (f"{version}_run_id", "run_id"):
        value = manifest.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    raise ComparisonError(f"{version.upper()} manifest has no run identity")


def manifest_status(manifest: Mapping[str, object]) -> str:
    for key in ("status", "run_status", "overall_status"):
        value = manifest.get(key)
        if isinstance(value, str):
            return value.upper()
    return "UNKNOWN"


def source_sha(manifest: Mapping[str, object]) -> str:
    for container_name in ("source", "input", "canonical_source"):
        container = manifest.get(container_name)
        if isinstance(container, dict):
            for key in ("sha256", "source_sha256", "input_sha256"):
                value = container.get(key)
                if isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{64}", value):
                    return value.lower()
    for key in ("source_sha256", "input_sha256"):
        value = manifest.get(key)
        if isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{64}", value):
            return value.lower()
    raise ComparisonError("Run manifest has no canonical 64-character source SHA-256")


def verify_checksums(run_dir: Path) -> list[str]:
    checksum_path = next((run_dir / name for name in ("SHA256SUMS", "checksums.sha256") if (run_dir / name).is_file()), None)
    if checksum_path is None:
        return ["CHECKSUM_FILE_NOT_PRESENT"]
    verified: list[str] = []
    for line in checksum_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            raise ComparisonError(f"Malformed checksum line in {checksum_path.name}")
        relative = Path(parts[1])
        if relative.is_absolute() or ".." in relative.parts:
            raise ComparisonError("Checksum path escapes its run directory")
        target = run_dir / relative
        if not target.is_file() or sha256(target) != parts[0].lower():
            raise ComparisonError(f"Run checksum mismatch: {relative.as_posix()}")
        verified.append(relative.as_posix())
    return verified


def parse_approvals(path: Path) -> tuple[dict[str, object], list[dict[str, object]]]:
    register = load_json(path)
    approvals = register.get("approvals", [])
    if not isinstance(approvals, list):
        raise ComparisonError("approved_differences approvals must be an array")
    ids: set[str] = set()
    parsed: list[dict[str, object]] = []
    required = {"approval_id", "scope", "rule_id", "key", "status", "rationale", "expected_impact", "approver_role", "approved_at_utc", "expires_on"}
    for raw in approvals:
        if not isinstance(raw, dict) or required - set(raw):
            raise ComparisonError("Every approval must contain all governed fields")
        if raw["approval_id"] in ids or raw["key"] == "*" or raw["status"] != "APPROVED":
            raise ComparisonError("Approval IDs must be unique; wildcard and non-APPROVED entries are rejected")
        if raw["scope"] not in {"source", "schema", "row", "kpi", "mapping", "correction", "classification", "dashboard", "component"}:
            raise ComparisonError("Unknown approval scope")
        if not str(raw["rationale"]).strip() or not str(raw["expected_impact"]).strip() or not str(raw["approver_role"]).strip():
            raise ComparisonError("Approval rationale, impact, and role must be non-empty")
        raw = dict(raw)
        raw["expired"] = date.fromisoformat(str(raw["expires_on"])) < datetime.now(timezone.utc).date()
        raw["used_by"] = []
        ids.add(str(raw["approval_id"]))
        parsed.append(raw)
    return register, parsed


def apply_approval(scope: str, rule_id: str, key: str, status: str, approvals: list[dict[str, object]]) -> tuple[str, str]:
    if status == "PASS":
        return status, ""
    for approval in approvals:
        if approval["scope"] == scope and approval["rule_id"] == rule_id and approval["key"] == key and not approval["expired"]:
            approval["used_by"].append(f"{scope}:{rule_id}:{key}")
            return "APPROVED_DIFFERENCE", str(approval["approval_id"])
    return status, ""


def normalise(value: str, rule: Mapping[str, object]) -> str:
    kind = rule["kind"]
    if kind == "string":
        return value.strip()
    try:
        number = Decimal(value.strip())
    except InvalidOperation as exc:
        raise ComparisonError(f"Non-numeric shared value {value!r}") from exc
    if not number.is_finite() or (kind == "integer" and number != number.to_integral_value()):
        raise ComparisonError(f"Invalid {kind} shared value {value!r}")
    rendered = format(number, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def index_rows(rows: Sequence[Mapping[str, str]], key: str, side: str) -> dict[str, Mapping[str, str]]:
    counts = Counter(row.get(key, "") for row in rows)
    duplicates = sorted(item for item, count in counts.items() if not item or count != 1)
    if duplicates:
        raise ComparisonError(f"{side} has blank or duplicate ticket keys: {', '.join(duplicates[:10])}")
    return {row[key]: row for row in rows}


def compare_rows(v1_fields: Sequence[str], v1_rows: Sequence[Mapping[str, str]], v2_fields: Sequence[str], v2_rows: Sequence[Mapping[str, str]], config: Mapping[str, object], approvals: list[dict[str, object]]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    shared = config["shared_fields"]
    key_field = str(config["ticket_key"])
    schema_results: list[dict[str, object]] = []
    for field, rule in shared.items():
        present_v1, present_v2 = field in v1_fields, field in v2_fields
        status = "PASS" if present_v1 and present_v2 else "FAIL"
        result_key = field
        status, approval_id = apply_approval("schema", "PAR-003", result_key, status, approvals)
        schema_results.append({"rule_id": "PAR-003", "field": field, "expected_kind": rule["kind"], "v1_present": present_v1, "v2_present": present_v2, "status": status, "approval_id": approval_id})
    missing_required = [row["field"] for row in schema_results if row["status"] == "FAIL"]
    if missing_required:
        return schema_results, []
    v1_index = index_rows(v1_rows, key_field, "V1")
    v2_index = index_rows(v2_rows, key_field, "V2")
    row_results: list[dict[str, object]] = []
    for ticket_id in sorted(set(v1_index) | set(v2_index)):
        if ticket_id not in v1_index or ticket_id not in v2_index:
            for field in shared:
                key = f"{ticket_id}|{field}"
                status, approval_id = apply_approval("row", "PAR-005", key, "FAIL", approvals)
                row_results.append({"rule_id": "PAR-005", "ticket_id": ticket_id, "field": field, "v1_value": v1_index.get(ticket_id, {}).get(field, "MISSING_TICKET"), "v2_value": v2_index.get(ticket_id, {}).get(field, "MISSING_TICKET"), "difference": "MISSING_TICKET", "status": status, "approval_id": approval_id})
            continue
        for field, rule in shared.items():
            left = normalise(v1_index[ticket_id][field], rule)
            right = normalise(v2_index[ticket_id][field], rule)
            if rule["kind"] in {"decimal", "integer"}:
                difference = Decimal(right) - Decimal(left)
                passed = abs(difference) <= Decimal(str(rule["absolute_tolerance"]))
                rendered_difference = format(difference, "f")
            else:
                passed = left == right
                rendered_difference = "" if passed else "VALUE_MISMATCH"
            result_key = f"{ticket_id}|{field}"
            status, approval_id = apply_approval("row", "PAR-005", result_key, "PASS" if passed else "FAIL", approvals)
            row_results.append({"rule_id": "PAR-005", "ticket_id": ticket_id, "field": field, "v1_value": left, "v2_value": right, "difference": rendered_difference, "status": status, "approval_id": approval_id})
    return schema_results, row_results


def calculate_kpis(rows: Sequence[Mapping[str, str]], config: Mapping[str, object]) -> dict[tuple[str, str, str], Decimal]:
    output: dict[tuple[str, str, str], Decimal] = {}
    for rule in config["kpi_rules"]:
        kpi_id = str(rule["kpi_id"])
        dimensions = list(rule["dimensions"])
        if not dimensions:
            output[(kpi_id, "", "")] = Decimal(len(rows))
            continue
        groups = Counter("|".join(row[dimension] for dimension in dimensions) for row in rows)
        for group, count in sorted(groups.items()):
            output[(kpi_id, "|".join(dimensions), group)] = Decimal(count)
    return output


def compare_kpis(v1_rows: Sequence[Mapping[str, str]], v2_rows: Sequence[Mapping[str, str]], config: Mapping[str, object], approvals: list[dict[str, object]]) -> list[dict[str, object]]:
    left = calculate_kpis(v1_rows, config)
    right = calculate_kpis(v2_rows, config)
    tolerance_by_id = {rule["kpi_id"]: Decimal(str(rule["absolute_tolerance"])) for rule in config["kpi_rules"]}
    results: list[dict[str, object]] = []
    for key in sorted(set(left) | set(right)):
        kpi_id, dimensions, dimension_value = key
        v1_value, v2_value = left.get(key), right.get(key)
        difference = (v2_value - v1_value) if v1_value is not None and v2_value is not None else None
        passed = difference is not None and abs(difference) <= tolerance_by_id[kpi_id]
        approval_key = "|".join(key)
        status, approval_id = apply_approval("kpi", "PAR-006", approval_key, "PASS" if passed else "FAIL", approvals)
        results.append({"rule_id": "PAR-006", "kpi_id": kpi_id, "dimensions": dimensions, "dimension_value": dimension_value, "v1_value": "" if v1_value is None else format(v1_value, "f"), "v2_value": "" if v2_value is None else format(v2_value, "f"), "difference": "MISSING" if difference is None else format(difference, "f"), "tolerance": format(tolerance_by_id[kpi_id], "f"), "status": status, "approval_id": approval_id})
    return results


def compare_mappings(mapping_dir: Path, config: Mapping[str, object], approvals: list[dict[str, object]]) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for requirement in config["mapping_files"]:
        name = str(requirement["name"])
        path = mapping_dir / name
        fields: list[str] = []
        rows: list[dict[str, str]] = []
        if path.is_file():
            fields, rows = load_csv(path)
        lowered = [field.lower() for field in fields]
        has_v1 = any("v1" in field or "source" in field for field in lowered)
        has_v2 = any("v2" in field or "target" in field for field in lowered)
        has_status = any("status" in field or "relationship" in field for field in lowered)
        passed = path.is_file() and len(rows) >= int(requirement["minimum_rows"]) and has_v1 and has_v2 and has_status
        status, approval_id = apply_approval("mapping", "MAP-001", name, "PASS" if passed else "FAIL", approvals)
        results.append({"rule_id": "MAP-001", "mapping_file": name, "exists": path.is_file(), "row_count": len(rows), "minimum_rows": requirement["minimum_rows"], "has_v1_column": has_v1, "has_v2_column": has_v2, "has_status_column": has_status, "sha256": sha256(path) if path.is_file() else "", "status": status, "approval_id": approval_id})
    return results


def status_counts(collections: Sequence[Sequence[Mapping[str, object]]]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for collection in collections:
        counts.update(str(row["status"]) for row in collection)
    return counts


def _run_comparison_v1_compatibility(v1_run_dir: Path, v2_run_dir: Path, output_root: Path, config_path: Path = DEFAULT_CONFIG, approvals_path: Path = DEFAULT_APPROVALS, mapping_dir: Path = DEFAULT_MAPPING_DIR, v1_rows_path: Path | None = None, v2_rows_path: Path | None = None) -> Path:
    """Read-only compatibility implementation for interpreting schema-1 evidence.

    New comparisons must use :func:`run_comparison`, which executes the complete
    PAR-001 through PAR-010 catalogue below.
    """
    config = load_json(config_path)
    register, approvals = parse_approvals(approvals_path)
    v1_manifest_path, v2_manifest_path = find_manifest(v1_run_dir), find_manifest(v2_run_dir)
    v1_manifest, v2_manifest = load_json(v1_manifest_path), load_json(v2_manifest_path)
    accepted = {str(item).upper() for item in config["accepted_success_statuses"]}
    if manifest_status(v1_manifest) not in accepted or manifest_status(v2_manifest) not in accepted:
        raise ComparisonError("Both selected run manifests must report successful completion")
    v1_verified, v2_verified = verify_checksums(v1_run_dir), verify_checksums(v2_run_dir)
    v1_rows_file = find_rows(v1_run_dir, "v1", v1_rows_path)
    v2_rows_file = find_rows(v2_run_dir, "v2", v2_rows_path)
    v1_fields, v1_rows = load_csv(v1_rows_file)
    v2_fields, v2_rows = load_csv(v2_rows_file)
    v1_source, v2_source = source_sha(v1_manifest), source_sha(v2_manifest)
    identity_status, identity_approval = apply_approval("source", "PAR-001", "canonical_source_sha256", "PASS" if v1_source == v2_source else "FAIL", approvals)
    source_results = [{"rule_id": "PAR-001", "check": "canonical_source_sha256", "v1_value": v1_source, "v2_value": v2_source, "status": identity_status, "approval_id": identity_approval}]
    schema_results, row_results = compare_rows(v1_fields, v1_rows, v2_fields, v2_rows, config, approvals)
    kpi_results = compare_kpis(v1_rows, v2_rows, config, approvals) if row_results else []
    mapping_results = compare_mappings(mapping_dir, config, approvals)
    mapping_hashes = [row["sha256"] for row in mapping_results if row["sha256"]]
    identity_material = "|".join([sha256(v1_manifest_path), sha256(v2_manifest_path), sha256(v1_rows_file), sha256(v2_rows_file), sha256(config_path), sha256(approvals_path), *mapping_hashes])
    comparison_id = "cmp-" + hashlib.sha256(identity_material.encode("utf-8")).hexdigest()[:16]
    output_dir = output_root / comparison_id
    if output_dir.exists():
        raise ComparisonError(f"Immutable comparison already exists: {comparison_id}")
    results_dir, logs_dir = output_dir / "results", output_dir / "logs"
    results_dir.mkdir(parents=True)
    logs_dir.mkdir(parents=True)
    log_path = logs_dir / "comparison.jsonl"

    def log(event: str, status: str, **details: object) -> None:
        record = {"timestamp_utc": utc_now(), "level": "INFO", "event": event, "status": status, "comparison_id": comparison_id, "v1_run_id": manifest_run_id(v1_manifest, "v1"), "v2_run_id": manifest_run_id(v2_manifest, "v2")}
        record.update(details)
        with log_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    log("comparison_started", "RUNNING", v1_rows=len(v1_rows), v2_rows=len(v2_rows))
    output_specs = (
        ("source_identity.csv", ["rule_id", "check", "v1_value", "v2_value", "status", "approval_id"], source_results),
        ("schema_reconciliation.csv", ["rule_id", "field", "expected_kind", "v1_present", "v2_present", "status", "approval_id"], schema_results),
        ("row_reconciliation.csv", ["rule_id", "ticket_id", "field", "v1_value", "v2_value", "difference", "status", "approval_id"], row_results),
        ("kpi_parity.csv", ["rule_id", "kpi_id", "dimensions", "dimension_value", "v1_value", "v2_value", "difference", "tolerance", "status", "approval_id"], kpi_results),
        ("mapping_coverage.csv", ["rule_id", "mapping_file", "exists", "row_count", "minimum_rows", "has_v1_column", "has_v2_column", "has_status_column", "sha256", "status", "approval_id"], mapping_results),
    )
    output_files: list[Path] = []
    for name, fields, rows in output_specs:
        path = results_dir / name
        write_csv(path, fields, rows)
        output_files.append(path)
    expired = [item for item in approvals if item["expired"]]
    counts = status_counts([source_results, schema_results, row_results, kpi_results, mapping_results])
    overall = "PASS" if counts["FAIL"] == 0 and not expired else "FAIL"
    evaluated_register = dict(register)
    evaluated_register["evaluated_for_comparison_id"] = comparison_id
    evaluated_register["approvals"] = approvals
    approval_output = output_dir / "approved_differences.json"
    approval_output.write_text(json.dumps(evaluated_register, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    output_files.append(approval_output)
    comparison_manifest = {
        "schema_version": "1.0.0",
        "comparison_id": comparison_id,
        "status": overall,
        "created_at_utc": utc_now(),
        "v1_run_id": manifest_run_id(v1_manifest, "v1"),
        "v2_run_id": manifest_run_id(v2_manifest, "v2"),
        "input_identity": {"v1_manifest_sha256": sha256(v1_manifest_path), "v2_manifest_sha256": sha256(v2_manifest_path), "v1_rows_sha256": sha256(v1_rows_file), "v2_rows_sha256": sha256(v2_rows_file), "canonical_source_sha256": v1_source if v1_source == v2_source else "MISMATCH"},
        "policy": {"policy_id": config["policy_id"], "parity_sha256": sha256(config_path), "approved_differences_sha256": sha256(approvals_path)},
        "verified_run_files": {"v1": v1_verified, "v2": v2_verified},
        "result_counts": dict(sorted(counts.items())),
        "expired_approval_count": len(expired),
        "unused_active_approval_ids": [item["approval_id"] for item in approvals if not item["expired"] and not item["used_by"]],
        "outputs": {path.relative_to(output_dir).as_posix(): sha256(path) for path in output_files},
    }
    manifest_output = output_dir / "comparison_manifest.json"
    manifest_output.write_text(json.dumps(comparison_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    output_files.append(manifest_output)
    summary_output = output_dir / "comparison_summary.md"
    summary_output.write_text(
        "# V1-to-V2 comparison summary\n\n"
        f"- Comparison ID: `{comparison_id}`\n"
        f"- V1 run: `{comparison_manifest['v1_run_id']}`\n"
        f"- V2 run: `{comparison_manifest['v2_run_id']}`\n"
        f"- Overall status: **{overall}**\n"
        f"- PASS results: {counts['PASS']}\n"
        f"- Approved differences: {counts['APPROVED_DIFFERENCE']}\n"
        f"- Unapproved failures: {counts['FAIL']}\n"
        f"- Expired approvals: {len(expired)}\n\n"
        "The comparison independently checks canonical source identity, shared schema, ticket-key population, six shared field values, retained grouped KPIs, and required mapping coverage. V2-only improvements are governed by mappings and are not silently presented as V1 parity.\n",
        encoding="utf-8", newline="\n",
    )
    output_files.append(summary_output)
    log("comparison_completed", overall, failures=counts["FAIL"], approved_differences=counts["APPROVED_DIFFERENCE"], expired_approvals=len(expired))
    output_files.append(log_path)
    checksum_output = output_dir / "SHA256SUMS"
    checksum_output.write_text("\n".join(f"{sha256(path)}  {path.relative_to(output_dir).as_posix()}" for path in sorted(output_files)) + "\n", encoding="utf-8", newline="\n")
    return output_dir


def run_comparison(v1_run_dir: Path, v2_run_dir: Path, output_root: Path, config_path: Path = DEFAULT_CONFIG, approvals_path: Path = DEFAULT_APPROVALS, mapping_dir: Path = DEFAULT_MAPPING_DIR, v1_rows_path: Path | None = None, v2_rows_path: Path | None = None) -> Path:
    """Execute all authoritative PAR-001..PAR-010 rules and package evidence."""

    config = load_json(config_path)
    register, approvals = parse_approvals(approvals_path)
    v1_manifest_path, v2_manifest_path = find_manifest(v1_run_dir), find_manifest(v2_run_dir)
    v1_manifest, v2_manifest = load_json(v1_manifest_path), load_json(v2_manifest_path)
    accepted = {str(item).upper() for item in config["accepted_success_statuses"]}
    if manifest_status(v1_manifest) not in accepted or manifest_status(v2_manifest) not in accepted:
        raise ComparisonError("Both selected run manifests must report successful completion")
    if v1_manifest.get("artifact_type") != "machine-generated-current-evidence" or v2_manifest.get("artifact_type") != "machine-generated-current-evidence":
        raise ComparisonError("Both manifests must identify machine-generated current evidence")

    v1_verified, v2_verified = verify_checksums(v1_run_dir), verify_checksums(v2_run_dir)
    v1_rows_file, v2_rows_file = find_rows(v1_run_dir, "v1", v1_rows_path), find_rows(v2_run_dir, "v2", v2_rows_path)
    v1_fields, v1_rows = load_csv(v1_rows_file)
    v2_fields, v2_rows = load_csv(v2_rows_file)
    canonical_source_path = REPO_ROOT / str(config["canonical_source_path"])
    source_fields, source_rows = load_csv(canonical_source_path)
    baseline_reference_path = REPO_ROOT / str(config["baseline_reference_path"])
    baseline_reference = load_json(baseline_reference_path)
    if sha256(canonical_source_path) not in {source_sha(v1_manifest), source_sha(v2_manifest)}:
        raise ComparisonError("Selected runs are not bound to the configured canonical source")

    par001 = evaluate_par001(REPO_ROOT, v1_run_dir, v1_manifest, config, approvals, apply_approval)
    par002 = evaluate_par002(v1_manifest, v2_manifest, v1_rows, v2_rows, approvals, apply_approval)
    schema_prerequisites, par005 = compare_rows(v1_fields, v1_rows, v2_fields, v2_rows, config, approvals)
    par003 = evaluate_par003(mapping_dir, baseline_reference, v1_fields, v1_rows, v2_fields, v2_rows, approvals, apply_approval)
    for item in schema_prerequisites:
        par003.append({
            "rule_id": "PAR-003",
            "check": f"shared_field_present:{item['field']}",
            "v1_value": str(item["v1_present"]),
            "v2_value": str(item["v2_present"]),
            "mapping_count": "",
            "status": item["status"],
            "approval_id": item["approval_id"],
            "evidence": "selected V1 and V2 row-export headers",
        })
    par004 = evaluate_par004(v2_run_dir, v1_manifest, v2_manifest, source_rows, v1_rows, v2_rows, approvals, apply_approval)
    par006 = compare_kpis(v1_rows, v2_rows, config, approvals) if par005 else []
    par007, classification_views = evaluate_par007(REPO_ROOT, mapping_dir, source_rows, v2_rows, config, approvals, apply_approval)
    par008, affected_ids = evaluate_par008(classification_views, config, approvals, apply_approval)
    par009 = evaluate_par009(REPO_ROOT, mapping_dir, v2_run_dir, config, approvals, apply_approval)
    par010 = evaluate_par010(mapping_dir, config, approvals, apply_approval)
    mapping_health = compare_mappings(mapping_dir, config, approvals)

    collections = {
        "PAR-001": par001, "PAR-002": par002, "PAR-003": par003, "PAR-004": par004,
        "PAR-005": par005, "PAR-006": par006, "PAR-007": par007, "PAR-008": par008,
        "PAR-009": par009, "PAR-010": par010,
    }
    evidence_names = {rule_id: f"results/{rule_id.lower().replace('-', '_')}.csv" for rule_id in collections}

    binding_paths = [
        v1_manifest_path, v2_manifest_path, v1_rows_file, v2_rows_file, config_path,
        approvals_path, baseline_reference_path, canonical_source_path, Path(__file__).resolve(),
        Path(__file__).resolve().with_name("parity_rules.py"),
        v2_run_dir / "dashboard" / "dashboard_manifest.json",
    ]
    binding_paths.extend(mapping_dir / str(item["name"]) for item in config["mapping_files"])
    binding_paths.extend(REPO_ROOT / str(path) for path in config["bi_catalogues"].values())
    missing_bindings = [path.name for path in binding_paths if not path.is_file()]
    if missing_bindings:
        raise ComparisonError("Comparison evidence binding is incomplete: " + ", ".join(sorted(missing_bindings)))
    identity_material = "|".join(sha256(path) for path in binding_paths)
    comparison_id = "cmp-" + hashlib.sha256(identity_material.encode("utf-8")).hexdigest()[:16]
    output_dir = output_root / comparison_id
    if output_dir.exists():
        raise ComparisonError(f"Immutable comparison already exists: {comparison_id}")
    results_dir, logs_dir = output_dir / "results", output_dir / "logs"
    results_dir.mkdir(parents=True)
    logs_dir.mkdir(parents=True)
    log_path = logs_dir / "comparison.jsonl"
    v1_run_id, v2_run_id = manifest_run_id(v1_manifest, "v1"), manifest_run_id(v2_manifest, "v2")

    def log(event: str, status: str, **details: object) -> None:
        record = {"timestamp_utc": utc_now(), "level": "INFO", "event": event, "status": status, "comparison_id": comparison_id, "v1_run_id": v1_run_id, "v2_run_id": v2_run_id}
        record.update(details)
        with log_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    log("comparison_started", "RUNNING", par_rules=10, v1_rows=len(v1_rows), v2_rows=len(v2_rows), conditional_extensions_in_retained_parity=False)
    output_specs = (
        ("par_001.csv", ["rule_id", "check", "approved_reference", "observed_value", "status", "approval_id", "evidence"], par001),
        ("par_002.csv", ["rule_id", "check", "v1_value", "v2_value", "bridge_policy", "status", "approval_id", "evidence"], par002),
        ("par_003.csv", ["rule_id", "check", "v1_value", "v2_value", "mapping_count", "status", "approval_id", "evidence"], par003),
        ("par_004.csv", ["rule_id", "check", "source_rows", "v1_accepted", "v2_accepted", "v2_rejected", "observed_difference", "status", "approval_id", "evidence"], par004),
        ("par_005.csv", ["rule_id", "ticket_id", "field", "v1_value", "v2_value", "difference", "status", "approval_id"], par005),
        ("par_006.csv", ["rule_id", "kpi_id", "dimensions", "dimension_value", "v1_value", "v2_value", "difference", "tolerance", "status", "approval_id"], par006),
        ("par_007.csv", ["rule_id", "classification", "relationship", "v1_rule", "v2_rule", "v1_value", "v2_value", "affected_record_count", "decision_id", "decision_status", "explanation", "owner", "review_condition", "status", "approval_id"], par007),
        ("par_008.csv", ["rule_id", "classification", "v1_class", "v2_class", "record_count", "changed_record_count", "parity_treatment", "decision_id", "status", "approval_id"], par008),
        ("par_009.csv", ["rule_id", "dashboard_map_id", "relationship_status", "delivery_status", "power_bi_delivery_status", "v2_page", "html_page_and_visual_match", "bi_page_match", "bi_visual_inventory_match", "measure_catalogue_coverage", "decision_id", "acceptance_evidence", "applicability", "status", "approval_id"], par009),
        ("par_010.csv", ["rule_id", "component_id", "capability", "map_occurrences", "treatment", "status_fields", "acceptance_test", "owner", "evidence_path", "decision_id", "status", "approval_id"], par010),
    )
    output_files: list[Path] = []
    for name, fields, rows in output_specs:
        path = results_dir / name
        write_csv(path, fields, rows)
        output_files.append(path)
    affected_path = results_dir / "par_008_affected_ids.csv"
    write_csv(affected_path, ["classification", "ticket_id", "v1_class", "v2_class", "decision_id"], affected_ids)
    output_files.append(affected_path)
    mapping_path = results_dir / "mapping_file_health.csv"
    write_csv(mapping_path, ["rule_id", "mapping_file", "exists", "row_count", "minimum_rows", "has_v1_column", "has_v2_column", "has_status_column", "sha256", "status", "approval_id"], mapping_health)
    output_files.append(mapping_path)

    # Stable compatibility names remain aliases of authoritative results, not extra rule executions.
    compatibility_specs = (
        ("source_identity.csv", output_specs[0][1], par001),
        ("schema_reconciliation.csv", output_specs[2][1], par003),
        ("row_reconciliation.csv", output_specs[4][1], par005),
        ("kpi_parity.csv", output_specs[5][1], par006),
        ("mapping_coverage.csv", ["rule_id", "mapping_file", "exists", "row_count", "minimum_rows", "has_v1_column", "has_v2_column", "has_status_column", "sha256", "status", "approval_id"], mapping_health),
    )
    for name, fields, rows in compatibility_specs:
        path = results_dir / name
        write_csv(path, fields, rows)
        output_files.append(path)

    rule_summary = build_rule_summary(config, collections, evidence_names)
    rule_summary_path = results_dir / "parity_rule_summary.csv"
    rule_summary_fields = ["rule_id", "severity", "description", "result_count", "pass_count", "approved_difference_count", "not_applicable_count", "fail_count", "status", "evidence_file"]
    write_csv(rule_summary_path, rule_summary_fields, rule_summary)
    output_files.append(rule_summary_path)
    rule_summary_json = results_dir / "parity_rule_summary.json"
    rule_summary_json.write_text(json.dumps({"schema_version": "2.0.0", "comparison_id": comparison_id, "rules": rule_summary}, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    output_files.append(rule_summary_json)

    expired = [item for item in approvals if item["expired"]]
    counts = status_counts(list(collections.values()))
    overall = "PASS" if all(row["status"] == "PASS" for row in rule_summary) and not expired and not any(row["status"] == "FAIL" for row in mapping_health) else "FAIL"
    evaluated_register = dict(register)
    evaluated_register["evaluated_for_comparison_id"] = comparison_id
    evaluated_register["approvals"] = approvals
    approval_output = output_dir / "approved_differences.json"
    approval_output.write_text(json.dumps(evaluated_register, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    output_files.append(approval_output)

    summary_output = output_dir / "comparison_summary.md"
    rule_lines = "\n".join(f"| {row['rule_id']} | {row['severity']} | {row['result_count']} | {row['pass_count']} | {row['not_applicable_count']} | {row['fail_count']} | {row['status']} |" for row in rule_summary)
    summary_output.write_text(
        "# V1-to-V2 comparison summary\n\n"
        f"- Comparison ID: `{comparison_id}`\n- V1 run: `{v1_run_id}`\n- V2 run: `{v2_run_id}`\n"
        f"- Overall status: **{overall}**\n- Applicable PASS results: {counts['PASS']}\n"
        f"- Governed not-applicable results: {counts['NOT_APPLICABLE']}\n- Approved differences: {counts['APPROVED_DIFFERENCE']}\n"
        f"- Unapproved failures: {counts['FAIL']}\n- Expired approvals: {len(expired)}\n\n"
        "| Rule | Severity | Results | Pass | N/A | Fail | Status |\n|---|---:|---:|---:|---:|---:|---|\n" + rule_lines + "\n\n"
        "Conditional V2 extensions are explicitly excluded from retained parity counts. PAR-007 and PAR-008 govern intended corrections separately; PAR-009 distinguishes the executable HTML inventory from the honest Power BI static build specification.\n",
        encoding="utf-8", newline="\n",
    )
    output_files.append(summary_output)
    log("comparison_completed", overall, failures=counts["FAIL"], not_applicable=counts["NOT_APPLICABLE"], expired_approvals=len(expired))
    output_files.append(log_path)

    comparison_manifest = {
        "schema_version": "2.0.0",
        "artifact_type": "machine-generated-current-evidence",
        "comparison_id": comparison_id,
        "status": overall,
        "created_at_utc": utc_now(),
        "v1_run_id": v1_run_id,
        "v2_run_id": v2_run_id,
        "input_identity": {"v1_manifest_sha256": sha256(v1_manifest_path), "v2_manifest_sha256": sha256(v2_manifest_path), "v1_rows_sha256": sha256(v1_rows_file), "v2_rows_sha256": sha256(v2_rows_file), "canonical_source_sha256": source_sha(v1_manifest)},
        "policy": {"policy_id": config["policy_id"], "parity_sha256": sha256(config_path), "approved_differences_sha256": sha256(approvals_path), "engine_sha256": sha256(Path(__file__).resolve()), "parity_rules_sha256": sha256(Path(__file__).resolve().with_name("parity_rules.py"))},
        "parity_rules": {row["rule_id"]: {"status": row["status"], "result_count": row["result_count"], "fail_count": row["fail_count"], "evidence_file": row["evidence_file"]} for row in rule_summary},
        "conditional_extensions_in_retained_parity": False,
        "verified_run_files": {"v1": v1_verified, "v2": v2_verified},
        "result_counts": dict(sorted(counts.items())),
        "expired_approval_count": len(expired),
        "unused_active_approval_ids": [item["approval_id"] for item in approvals if not item["expired"] and not item["used_by"]],
        "outputs": {path.relative_to(output_dir).as_posix(): sha256(path) for path in output_files},
    }
    manifest_output = output_dir / "comparison_manifest.json"
    manifest_output.write_text(json.dumps(comparison_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    output_files.append(manifest_output)
    checksum_output = output_dir / "SHA256SUMS"
    checksum_output.write_text("\n".join(f"{sha256(path)}  {path.relative_to(output_dir).as_posix()}" for path in sorted(output_files)) + "\n", encoding="utf-8", newline="\n")
    return output_dir
