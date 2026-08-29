"""Fail-closed, rule-level data-quality validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import re
from time import perf_counter
from typing import Any, Callable

from .transform import parse_utc, severity_score


@dataclass(frozen=True)
class DQResult:
    rule_id: str
    rule_version: str
    dataset: str
    severity: str
    expected: str
    observed: str
    status: str
    failure_count: int
    safe_sample_ids: list[str]
    duration_ms: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ValidationReport:
    results: list[DQResult]
    source_rows: int
    accepted_rows: int
    rejected_rows: int

    @property
    def blocker_count(self) -> int:
        return sum(result.status == "FAIL" and result.severity in {"BLOCKER", "HIGH"} for result in self.results)

    @property
    def passed(self) -> bool:
        return self.blocker_count == 0

    def summary(self) -> dict[str, Any]:
        status_counts: dict[str, int] = {}
        for result in self.results:
            status_counts[result.status] = status_counts.get(result.status, 0) + 1
        return {
            "overall_status": "PASS" if self.passed else "FAIL",
            "rule_count": len(self.results),
            "blocker_count": self.blocker_count,
            "status_counts": status_counts,
            "source_rows": self.source_rows,
            "accepted_rows": self.accepted_rows,
            "rejected_rows": self.rejected_rows,
            "row_reconciliation_difference": self.source_rows - self.accepted_rows - self.rejected_rows,
        }


def _safe_ids(rows: list[dict[str, Any]], limit: int = 10) -> list[str]:
    return [str(row.get("ticket_id") or f"row:{row.get('source_row_number', '?')}")[:80] for row in rows[:limit]]


def _result(
    rule_id: str,
    severity: str,
    expected: str,
    failures: list[dict[str, Any]],
    started: float,
    *,
    dataset: str = "tickets_curated",
    observed: str | None = None,
) -> DQResult:
    return DQResult(
        rule_id=rule_id,
        rule_version="2.0.0",
        dataset=dataset,
        severity=severity,
        expected=expected,
        observed=observed or f"{len(failures)} failing rows",
        status="PASS" if not failures else "FAIL",
        failure_count=len(failures),
        safe_sample_ids=_safe_ids(failures),
        duration_ms=max(0, int((perf_counter() - started) * 1000)),
    )


def validate_rows(
    rows: list[dict[str, Any]],
    rejected: list[dict[str, Any]],
    *,
    source_rows: int,
    contract: dict[str, Any],
) -> ValidationReport:
    results: list[DQResult] = []

    started = perf_counter()
    output_fields = list(contract.get("output_fields", []))
    failures = [row for row in rows if list(row) != output_fields]
    if not output_fields:
        failures.append({"ticket_id": "contract", "source_row_number": 0})
    results.append(_result("CON-001", "BLOCKER", "Curated rows match the exact ordered output contract", failures, started, dataset="curated_contract"))

    started = perf_counter()
    blank_ids = [row for row in rows if not str(row.get("ticket_id", "")).strip()]
    results.append(_result("KEY-001", "BLOCKER", "ticket_id is populated", blank_ids, started))

    started = perf_counter()
    seen: set[str] = set()
    duplicates: list[dict[str, Any]] = []
    for row in rows:
        ticket_id = str(row.get("ticket_id", ""))
        if ticket_id in seen:
            duplicates.append(row)
        seen.add(ticket_id)
    results.append(_result("KEY-002", "BLOCKER", "ticket_id is unique at ticket grain", duplicates, started))

    allowed = contract.get("allowed_values", {})
    started = perf_counter()
    domain_failures = [
        row for row in rows
        if any(str(row.get(field, "")) not in set(values) for field, values in allowed.items())
    ]
    results.append(_result("DOM-001", "BLOCKER", "Governed fields use declared domain values", domain_failures, started))

    started = perf_counter()
    boolean_fields = ("security_incident_flag", "data_loss_flag", "critical_flag", "risk_flag", "high_impact_flag")
    boolean_failures = [row for row in rows if any(not isinstance(row.get(field), bool) for field in boolean_fields)]
    results.append(_result("DOM-002", "BLOCKER", "Boolean fields contain true or false", boolean_failures, started))

    bounds = contract.get("numeric_bounds", {})
    started = perf_counter()
    numeric_failures: list[dict[str, Any]] = []
    for row in rows:
        for field, limits in bounds.items():
            if field not in row or row.get(field) in (None, ""):
                continue
            try:
                value = float(row[field])
            except (TypeError, ValueError):
                numeric_failures.append(row)
                break
            if value < float(limits[0]) or value > float(limits[1]):
                numeric_failures.append(row)
                break
    results.append(_result("NUM-001", "BLOCKER", "Numeric values remain inside contract bounds", numeric_failures, started))

    started = perf_counter()
    chronology_failures: list[dict[str, Any]] = []
    terminal_failures: list[dict[str, Any]] = []
    for row in rows:
        try:
            opened = parse_utc(row.get("opened_at_utc"), required=True)
            resolved = parse_utc(row.get("resolved_at_utc"), required=False)
        except (TypeError, ValueError):
            chronology_failures.append(row)
            continue
        if opened and resolved and resolved < opened:
            chronology_failures.append(row)
        terminal = str(row.get("status")) in {"Resolved", "Closed"}
        if terminal != bool(resolved):
            terminal_failures.append(row)
    results.append(_result("TIME-001", "BLOCKER", "Timestamps are valid UTC and resolution is not before opening", chronology_failures, started))
    results.append(_result("TIME-003", "HIGH", "Terminal tickets have resolution timestamps and non-terminal tickets do not", terminal_failures, started))

    started = perf_counter()
    derived_failures: list[dict[str, Any]] = []
    for row in rows:
        expected_severity = severity_score(
            priority=str(row["priority"]),
            downtime_minutes=float(row["downtime_minutes"]),
            customers_affected=int(row["customers_affected"]),
            error_rate_pct=float(row["error_rate_pct"]),
            security_incident=bool(row["security_incident_flag"]),
            data_loss=bool(row["data_loss_flag"]),
        )
        expected_critical = str(row["priority"]) == "P1" or bool(row["security_incident_flag"]) or bool(row["data_loss_flag"])
        expected_risk = bool(row["security_incident_flag"]) or bool(row["data_loss_flag"]) or float(row["error_rate_pct"]) >= 5.0 or int(row["customers_affected"]) >= 5000
        expected_high = expected_severity >= 65.0 or float(row["downtime_minutes"]) >= 240.0 or int(row["customers_affected"]) >= 10000
        expected_sla: bool | str = int(row["resolution_minutes"]) <= int(row["sla_target_minutes"]) if str(row["status"]) in {"Resolved", "Closed"} else ""
        if (
            abs(float(row["incident_severity"]) - expected_severity) > 0.0001
            or bool(row["critical_flag"]) != expected_critical
            or bool(row["risk_flag"]) != expected_risk
            or bool(row["high_impact_flag"]) != expected_high
            or row["sla_met_flag"] != expected_sla
        ):
            derived_failures.append(row)
    results.append(_result("DER-001", "HIGH", "Derived fields recompute from transformation version 2.0.0", derived_failures, started))

    started = perf_counter()
    difference = source_rows - len(rows) - len(rejected)
    reconciliation_failures = [] if difference == 0 else [{"ticket_id": "reconciliation", "source_row_number": 0}]
    results.append(_result(
        "LIN-001", "BLOCKER", "source rows = accepted rows + rejected rows", reconciliation_failures, started,
        dataset="row_bridge", observed=f"difference={difference}",
    ))

    started = perf_counter()
    rejection_failures = [dict(row) for row in rejected]
    results.append(_result("TRN-001", "BLOCKER", "No source rows fail typed transformation", rejection_failures, started, dataset="quarantine"))

    started = perf_counter()
    suspicious = re.compile(r"(password|secret|token|postgres(?:ql)?://|api[_-]?key)", re.IGNORECASE)
    privacy_failures = [row for row in rows if any(suspicious.search(str(value or "")) for value in row.values())]
    results.append(_result("PRIV-001", "BLOCKER", "Curated values contain no credential-like material", privacy_failures, started))

    return ValidationReport(results, source_rows, len(rows), len(rejected))
