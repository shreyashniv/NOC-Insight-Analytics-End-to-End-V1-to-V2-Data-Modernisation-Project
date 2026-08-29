"""Independent evaluators for the authoritative PAR-001 through PAR-010 suite."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Callable, Mapping, Sequence


Approval = Callable[[str, str, str, str, list[dict[str, object]]], tuple[str, str]]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        return [], []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), [
            {key: (value or "").strip() for key, value in row.items()} for row in reader
        ]


def _status(approve: Approval, approvals: list[dict[str, object]], scope: str, rule_id: str, key: str, passed: bool) -> tuple[str, str]:
    return approve(scope, rule_id, key, "PASS" if passed else "FAIL", approvals)


def _source_sha(manifest: Mapping[str, object]) -> str:
    for name in ("source", "input", "canonical_source"):
        value = manifest.get(name)
        if isinstance(value, dict) and isinstance(value.get("sha256"), str):
            return str(value["sha256"]).lower()
    return str(manifest.get("source_sha256", manifest.get("input_sha256", ""))).lower()


def _source_rows(manifest: Mapping[str, object]) -> int:
    for name in ("source", "input", "canonical_source"):
        value = manifest.get(name)
        if isinstance(value, dict) and value.get("row_count") is not None:
            return int(value["row_count"])
    rows = manifest.get("rows")
    return int(rows.get("source", -1)) if isinstance(rows, dict) else -1


def _cohort_hash(rows: Sequence[Mapping[str, str]]) -> str:
    payload = "\n".join(sorted(row.get("ticket_id", "") for row in rows)) + "\n"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def evaluate_par001(repo_root: Path, v1_run_dir: Path, v1_manifest: Mapping[str, object], config: Mapping[str, object], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    reference_path = repo_root / str(config["baseline_reference_path"])
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    checks: list[tuple[str, str, str, str]] = [
        ("audited_source_snapshot_commit", str(reference["audited_source_snapshot_commit"]), str(v1_manifest.get("audited_source_snapshot_commit", "")), "V1 manifest and baseline reference"),
        ("baseline_manifest_sha256", _sha(reference_path), str(v1_manifest.get("baseline_manifest_sha256", "")), "V1 manifest"),
        ("canonical_source_sha256", str(reference["canonical_source"]["sha256"]), _source_sha(v1_manifest), "V1 manifest source"),
    ]
    frozen = {str(item["path"]): str(item["sha256"]) for item in reference["frozen_files"]}
    for name in ("metric_results.csv", "grouped_results.csv", "tickets_projection.csv"):
        reference_relative = f"V1_operational_baseline/expected_results/{name}"
        expected = frozen[reference_relative]
        run_relative = "data/tickets_projection.csv" if name == "tickets_projection.csv" else f"results/{name}"
        run_path = v1_run_dir / run_relative
        checks.append((f"expected_result:{name}", expected, _sha(run_path) if run_path.is_file() else "MISSING", run_relative))
    results: list[dict[str, object]] = []
    for key, expected, observed, evidence in checks:
        status, approval = _status(approve, approvals, "source", "PAR-001", key, expected == observed)
        results.append({"rule_id": "PAR-001", "check": key, "approved_reference": expected, "observed_value": observed, "status": status, "approval_id": approval, "evidence": evidence})
    return results


def evaluate_par002(v1_manifest: Mapping[str, object], v2_manifest: Mapping[str, object], v1_rows: Sequence[Mapping[str, str]], v2_rows: Sequence[Mapping[str, str]], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    checks = [
        ("source_sha256", _source_sha(v1_manifest), _source_sha(v2_manifest), "Exact immutable source hash"),
        ("source_row_count", str(_source_rows(v1_manifest)), str(_source_rows(v2_manifest)), "Manifest source population"),
        ("ticket_id_cohort_hash", _cohort_hash(v1_rows), _cohort_hash(v2_rows), "Sorted ticket_id cohort"),
    ]
    results = []
    for key, left, right, policy in checks:
        status, approval = _status(approve, approvals, "source", "PAR-002", key, left == right)
        results.append({"rule_id": "PAR-002", "check": key, "v1_value": left, "v2_value": right, "bridge_policy": policy, "status": status, "approval_id": approval, "evidence": "selected run manifests and row exports"})
    return results


def evaluate_par003(mapping_dir: Path, baseline_reference: Mapping[str, object], v1_fields: Sequence[str], v1_rows: Sequence[Mapping[str, str]], v2_fields: Sequence[str], v2_rows: Sequence[Mapping[str, str]], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    _, schema_rows = _csv(mapping_dir / "schema-mapping.csv")
    key_maps = [row for row in schema_rows if row.get("source_field") == "ticket_id" and row.get("relationship_status") == "PARITY_REQUIRED"]
    v1_ids = [row.get("ticket_id", "") for row in v1_rows]
    v2_ids = [row.get("ticket_id", "") for row in v2_rows]
    checks = [
        ("declared_grain", str(baseline_reference.get("grain", "")), "one row per ticket_id", len(key_maps)),
        ("ticket_key_present", str("ticket_id" in v1_fields), str("ticket_id" in v2_fields), len(key_maps)),
        ("ticket_key_unique", str(len(v1_ids) == len(set(v1_ids)) and "" not in v1_ids), str(len(v2_ids) == len(set(v2_ids)) and "" not in v2_ids), len(key_maps)),
        ("ticket_key_mapping_count", "1", str(len(key_maps)), len(key_maps)),
    ]
    results = []
    for key, left, right, count in checks:
        status, approval = _status(approve, approvals, "schema", "PAR-003", key, left == right)
        results.append({"rule_id": "PAR-003", "check": key, "v1_value": left, "v2_value": right, "mapping_count": count, "status": status, "approval_id": approval, "evidence": "BASELINE_MANIFEST and schema-mapping.csv"})
    return results


def evaluate_par004(v2_run_dir: Path, v1_manifest: Mapping[str, object], v2_manifest: Mapping[str, object], source_rows: Sequence[Mapping[str, str]], v1_rows: Sequence[Mapping[str, str]], v2_rows: Sequence[Mapping[str, str]], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    rows_block = v2_manifest.get("rows", {})
    accepted = int(rows_block.get("accepted", len(v2_rows))) if isinstance(rows_block, dict) else len(v2_rows)
    rejected = int(rows_block.get("rejected", max(0, len(source_rows) - accepted))) if isinstance(rows_block, dict) else max(0, len(source_rows) - accepted)
    _, quarantine = _csv(v2_run_dir / "data" / "quarantine" / "rejected_records.csv")
    source_count = len(source_rows)
    checks = [
        ("v1_population_equation", source_count, len(v1_rows), 0, source_count - len(v1_rows)),
        ("v2_population_equation", source_count, accepted, rejected, source_count - accepted - rejected),
        ("v2_exported_accepted", source_count, len(v2_rows), rejected, accepted - len(v2_rows)),
        ("quarantine_quantification", source_count, accepted, len(quarantine), rejected - len(quarantine)),
    ]
    results = []
    for key, source, v1_accepted, v2_rejected, difference in checks:
        passed = difference == 0
        if key == "quarantine_quantification" and rejected:
            passed = passed and all((row.get("ticket_id") or row.get("source_row_number")) and (row.get("rule_id") or row.get("reason")) for row in quarantine)
        status, approval = _status(approve, approvals, "row", "PAR-004", key, passed)
        results.append({"rule_id": "PAR-004", "check": key, "source_rows": source, "v1_accepted": v1_accepted if key == "v1_population_equation" else len(v1_rows), "v2_accepted": accepted, "v2_rejected": v2_rejected, "observed_difference": difference, "status": status, "approval_id": approval, "evidence": "run row counts and quarantine export"})
    return results


def _truth(value: object) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes"}


def _historical_views(source_rows: Sequence[Mapping[str, str]], v2_rows: Sequence[Mapping[str, str]]) -> dict[str, dict[str, tuple[object, object]]]:
    current = {row["ticket_id"]: row for row in v2_rows}
    severities: dict[str, Decimal] = {}
    for row in source_rows:
        severities[row["ticket_id"]] = Decimal("0.5") * Decimal(row["downtime_minutes"]) + Decimal("0.3") * Decimal(row["customers_affected"]) + Decimal("0.2") * Decimal(row["error_rate_pct"])
    mean_severity = sum(severities.values()) / Decimal(len(severities))
    views: dict[str, dict[str, tuple[object, object]]] = {name: {} for name in ("incident_severity", "critical_flag", "risk_flag", "high_impact_flag")}
    for row in source_rows:
        ticket_id = row["ticket_id"]
        if ticket_id not in current:
            continue
        v2 = current[ticket_id]
        severity = severities[ticket_id]
        views["incident_severity"][ticket_id] = (severity, Decimal(v2["incident_severity"]))
        views["critical_flag"][ticket_id] = (row["priority"] == "P1", _truth(v2["critical_flag"]))
        views["risk_flag"][ticket_id] = (_truth(row["security_incident_flag"]) or _truth(row["data_loss_flag"]), _truth(v2["risk_flag"]))
        views["high_impact_flag"][ticket_id] = (severity > mean_severity, _truth(v2["high_impact_flag"]))
    return views


def _decision_rows(path: Path) -> dict[str, dict[str, str]]:
    decisions: dict[str, dict[str, str]] = {}
    if not path.is_file():
        return decisions
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ADR-"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 7:
            decisions[cells[0]] = {"status": cells[2], "owner": cells[4], "evidence": cells[5], "review": cells[6]}
    return decisions


def evaluate_par007(repo_root: Path, mapping_dir: Path, source_rows: Sequence[Mapping[str, str]], v2_rows: Sequence[Mapping[str, str]], config: Mapping[str, object], approvals: list[dict[str, object]], approve: Approval) -> tuple[list[dict[str, object]], dict[str, dict[str, tuple[object, object]]]]:
    _, components = _csv(mapping_dir / "component-mapping.csv")
    component_index = {row.get("component_id", ""): row for row in components}
    decisions = _decision_rows(repo_root / str(config["decision_log_path"]))
    views = _historical_views(source_rows, v2_rows)
    results = []
    for spec in config["intended_corrections"]:
        name, kind, component_id, decision_id = str(spec["classification"]), str(spec["kind"]), str(spec["component_id"]), str(spec["decision_id"])
        values = views[name]
        if kind == "boolean":
            old = sum(bool(pair[0]) for pair in values.values())
            new = sum(bool(pair[1]) for pair in values.values())
            affected = sum(pair[0] != pair[1] for pair in values.values())
            old_value, new_value = str(old), str(new)
        else:
            old_mean = sum(Decimal(pair[0]) for pair in values.values()) / Decimal(len(values))
            new_mean = sum(Decimal(pair[1]) for pair in values.values()) / Decimal(len(values))
            affected = sum(abs(Decimal(pair[0]) - Decimal(pair[1])) > Decimal("0.000001") for pair in values.values())
            old_value, new_value = format(old_mean.quantize(Decimal("0.0001")), "f"), format(new_mean.quantize(Decimal("0.0001")), "f")
        component, decision = component_index.get(component_id, {}), decisions.get(decision_id, {})
        passed = component.get("relationship_status") == "INTENDED_CORRECTION" and component.get("decision_id") == decision_id and decision.get("status") == "ACCEPTED" and all(str(value).strip() for value in (component.get("parity_requirement"), component.get("owner"), component.get("evidence_contract"), decision.get("review")))
        status, approval = _status(approve, approvals, "correction", "PAR-007", name, passed)
        results.append({"rule_id": "PAR-007", "classification": name, "relationship": "INTENDED_CORRECTION", "v1_rule": "HISTORICAL_AUDIT_RULE_RECONSTRUCTION", "v2_rule": "2.0.0_CURATED_OUTPUT", "v1_value": old_value, "v2_value": new_value, "affected_record_count": affected, "decision_id": decision_id, "decision_status": decision.get("status", "MISSING"), "explanation": component.get("notes", ""), "owner": component.get("owner", decision.get("owner", "")), "review_condition": decision.get("review", ""), "status": status, "approval_id": approval})
    return results, views


def _class(value: object, kind: str) -> str:
    if kind == "boolean":
        return "TRUE" if bool(value) else "FALSE"
    number = Decimal(value)
    if number < 25:
        return "LOW_0_24_9999"
    if number < 50:
        return "MODERATE_25_49_9999"
    if number < 65:
        return "HIGH_50_64_9999"
    return "CRITICAL_65_PLUS"


def evaluate_par008(views: Mapping[str, Mapping[str, tuple[object, object]]], config: Mapping[str, object], approvals: list[dict[str, object]], approve: Approval) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    specs = {str(item["classification"]): item for item in config["intended_corrections"]}
    matrix_results: list[dict[str, object]] = []
    affected_ids: list[dict[str, object]] = []
    for name, values in views.items():
        kind, decision_id = str(specs[name]["kind"]), str(specs[name]["decision_id"])
        transitions: Counter[tuple[str, str]] = Counter()
        changed = 0
        for ticket_id, pair in sorted(values.items()):
            left, right = _class(pair[0], kind), _class(pair[1], kind)
            transitions[(left, right)] += 1
            if left != right:
                changed += 1
                affected_ids.append({"classification": name, "ticket_id": ticket_id, "v1_class": left, "v2_class": right, "decision_id": decision_id})
        for (left, right), count in sorted(transitions.items()):
            key = f"{name}|{left}|{right}"
            status, approval = _status(approve, approvals, "classification", "PAR-008", key, sum(transitions.values()) == len(values))
            matrix_results.append({"rule_id": "PAR-008", "classification": name, "v1_class": left, "v2_class": right, "record_count": count, "changed_record_count": changed, "parity_treatment": "GOVERNED_INTENDED_CORRECTION_NOT_RETAINED_PARITY", "decision_id": decision_id, "status": status, "approval_id": approval})
    return matrix_results, affected_ids


def _norm(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.lower()))


def _catalogue_values(rows: Sequence[Mapping[str, str]], columns: Sequence[str]) -> set[str]:
    values: set[str] = set()
    for row in rows:
        for column in columns:
            if row.get(column):
                values.add(_norm(row[column]))
    return values


def _measures_covered(raw: str, known: set[str]) -> bool:
    normal = _norm(raw.replace("[", "").replace("]", ""))
    if normal in {"no implicit measure", "no approved measure", "no approved current measure"}:
        return True
    residual = f" {normal} "
    matched = False
    for measure in sorted((item for item in known if item), key=len, reverse=True):
        token = f" {measure} "
        if token in residual:
            residual = residual.replace(token, " ")
            matched = True
    leftovers = {item for item in residual.split() if item not in {"and", "or"}}
    return matched and not leftovers


def evaluate_par009(repo_root: Path, mapping_dir: Path, v2_run_dir: Path, config: Mapping[str, object], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    _, mappings = _csv(mapping_dir / "dashboard-mapping.csv")
    dashboard_path = v2_run_dir / "dashboard" / "dashboard_manifest.json"
    dashboard = json.loads(dashboard_path.read_text(encoding="utf-8")) if dashboard_path.is_file() else {}
    pages = dashboard.get("pages", []) if isinstance(dashboard.get("pages", []), list) else []
    html_pages = {_norm(str(page.get("title", ""))): page for page in pages if isinstance(page, dict)}
    catalogues = config["bi_catalogues"]
    _, page_rows = _csv(repo_root / str(catalogues["pages"]))
    _, measure_rows = _csv(repo_root / str(catalogues["measures"]))
    _, visual_rows = _csv(repo_root / str(catalogues["visuals"]))
    bi_pages = _catalogue_values(page_rows, ("page_name", "page_title", "title"))
    measures = _catalogue_values(measure_rows, ("measure_name", "name", "power_bi_measure"))
    visual_page_ids = {row.get("page_id", "") for row in visual_rows if row.get("visual_id") and row.get("delivery_status")}
    page_ids = {_norm(row.get("page_name", "")): row.get("page_id", "") for row in page_rows}
    aliases = {_norm(key): _norm(value) for key, value in config.get("dashboard_page_aliases", {}).items()}
    results = []
    for row in mappings:
        map_id = row.get("dashboard_map_id", "")
        relationship = row.get("relationship_status", row.get("relationship", ""))
        delivery = row.get("delivery_status", "")
        pb_status = row.get("power_bi_delivery_status", row.get("power_bi_status", ""))
        page_name = _norm(row.get("v2_page", ""))
        effective_page = aliases.get(page_name, page_name)
        conditional = delivery in {"BLOCKED_MISSING_DATA", "DEFERRED", "NOT_APPLICABLE"} or relationship == "NOT_APPLICABLE"
        if conditional:
            status, approval = "NOT_APPLICABLE", ""
            page_match, bi_match, visual_match, measure_match = False, False, False, False
        else:
            page_match = effective_page in html_pages and bool(html_pages[effective_page].get("visuals"))
            bi_match = effective_page in bi_pages
            page_id = page_ids.get(effective_page, "")
            visual_match = page_id in visual_page_ids
            measure_match = _measures_covered(row.get("v2_measures", ""), measures)
            honest = pb_status in {"IN_PROGRESS", "STATIC_BUILD_SPECIFICATION"} and dashboard.get("power_bi_artifact_claim") is False
            complete = all(row.get(name, "").strip() for name in ("acceptance_evidence", "decision_id"))
            passed = page_match and bi_match and visual_match and measure_match and honest and complete
            status, approval = _status(approve, approvals, "dashboard", "PAR-009", map_id, passed)
        results.append({"rule_id": "PAR-009", "dashboard_map_id": map_id, "relationship_status": relationship, "delivery_status": delivery, "power_bi_delivery_status": pb_status, "v2_page": row.get("v2_page", ""), "html_page_and_visual_match": page_match, "bi_page_match": bi_match, "bi_visual_inventory_match": visual_match, "measure_catalogue_coverage": measure_match, "decision_id": row.get("decision_id", ""), "acceptance_evidence": row.get("acceptance_evidence", ""), "applicability": "CONDITIONAL_EXTENSION_EXCLUDED" if conditional else "APPLICABLE", "status": status, "approval_id": approval})
    return results


def evaluate_par010(mapping_dir: Path, config: Mapping[str, object], approvals: list[dict[str, object]], approve: Approval) -> list[dict[str, object]]:
    _, rows = _csv(mapping_dir / "component-mapping.csv")
    results = []
    for component_id in config["v1_components"]:
        matches = [row for row in rows if row.get("component_id") == component_id]
        row = matches[0] if matches else {}
        treatment = row.get("relationship_status", "")
        status_fields = f"v1={row.get('v1_status', '')};v2={row.get('delivery_status', row.get('v2_status', ''))}"
        acceptance = row.get("acceptance_test", row.get("parity_requirement", ""))
        evidence = row.get("evidence_path", row.get("evidence_contract", ""))
        passed = len(matches) == 1 and all(str(value).strip() for value in (treatment, row.get("v1_status", ""), row.get("delivery_status", row.get("v2_status", "")), acceptance, row.get("owner", ""), evidence, row.get("decision_id", "")))
        status, approval = _status(approve, approvals, "component", "PAR-010", str(component_id), passed)
        results.append({"rule_id": "PAR-010", "component_id": component_id, "capability": row.get("capability", "MISSING"), "map_occurrences": len(matches), "treatment": treatment, "status_fields": status_fields, "acceptance_test": acceptance, "owner": row.get("owner", ""), "evidence_path": evidence, "decision_id": row.get("decision_id", ""), "status": status, "approval_id": approval})
    return results


def build_rule_summary(config: Mapping[str, object], collections: Mapping[str, Sequence[Mapping[str, object]]], evidence: Mapping[str, str]) -> list[dict[str, object]]:
    definitions = config.get("par_rules", [])
    ids = [str(item.get("rule_id", "")) for item in definitions]
    if ids != [f"PAR-{index:03d}" for index in range(1, 11)] or len(set(ids)) != 10:
        raise ValueError("par_rules must declare PAR-001 through PAR-010 exactly once and in order")
    summary = []
    for definition in definitions:
        rule_id = str(definition["rule_id"])
        rows = list(collections.get(rule_id, []))
        counts = Counter(str(row.get("status", "")) for row in rows)
        failed = not rows or counts["FAIL"] > 0
        summary.append({"rule_id": rule_id, "severity": definition["severity"], "description": definition["description"], "result_count": len(rows), "pass_count": counts["PASS"], "approved_difference_count": counts["APPROVED_DIFFERENCE"], "not_applicable_count": counts["NOT_APPLICABLE"], "fail_count": counts["FAIL"] if rows else 1, "status": "FAIL" if failed else "PASS", "evidence_file": evidence[rule_id]})
    return summary

