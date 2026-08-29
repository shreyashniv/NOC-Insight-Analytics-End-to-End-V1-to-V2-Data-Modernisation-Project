"""Governed KPI calculations shared by the V2 pipeline and dashboard."""

from __future__ import annotations

from collections import Counter
from statistics import mean
from typing import Any, Iterable


def _number(value: Any) -> float:
    if value in (None, ""):
        return 0.0
    return float(value)


def _truth(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def percentile(values: Iterable[float], percentile_value: float) -> float:
    ordered = sorted(float(value) for value in values)
    if not ordered:
        return 0.0
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * percentile_value
    lower = int(rank)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = rank - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def group_count(rows: Iterable[dict[str, Any]], field: str) -> dict[str, int]:
    counts = Counter(str(row.get(field, "Unknown") or "Unknown") for row in rows)
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def calculate_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(rows)
    downtime = [_number(row.get("downtime_minutes")) for row in rows]
    customers = [_number(row.get("customers_affected")) for row in rows]
    resolution_hours = [_number(row.get("resolution_hours")) for row in rows if row.get("resolution_hours") not in (None, "")]
    severity = [_number(row.get("incident_severity")) for row in rows]
    opened = total
    resolved = sum(str(row.get("status", "")) in {"Resolved", "Closed"} for row in rows)
    backlog = total - resolved

    critical = sum(_truth(row.get("critical_flag")) for row in rows)
    risk = sum(_truth(row.get("risk_flag")) for row in rows)
    high_impact = sum(_truth(row.get("high_impact_flag")) for row in rows)
    sla_eligible = [row for row in rows if row.get("sla_met_flag") not in (None, "")]
    sla_met = sum(_truth(row.get("sla_met_flag")) for row in sla_eligible)

    return {
        "metric_version": "2.0.0",
        "total_tickets": total,
        "opened_tickets": opened,
        "resolved_tickets": resolved,
        "backlog_tickets": backlog,
        "critical_count": critical,
        "critical_rate": critical / total if total else 0.0,
        "risk_count": risk,
        "risk_rate": risk / total if total else 0.0,
        "high_impact_count": high_impact,
        "high_impact_rate": high_impact / total if total else 0.0,
        "total_downtime_minutes": round(sum(downtime), 4),
        "average_downtime_minutes": round(mean(downtime), 4) if downtime else 0.0,
        "customers_affected": int(sum(customers)),
        "customer_minutes_impacted": round(sum(a * b for a, b in zip(customers, downtime)), 4),
        "average_incident_severity": round(mean(severity), 4) if severity else 0.0,
        "average_resolution_hours": round(mean(resolution_hours), 4) if resolution_hours else 0.0,
        "p50_resolution_hours": round(percentile(resolution_hours, 0.50), 4),
        "p90_resolution_hours": round(percentile(resolution_hours, 0.90), 4),
        "sla_eligible_count": len(sla_eligible),
        "sla_met_count": sla_met,
        "sla_compliance_rate": sla_met / len(sla_eligible) if sla_eligible else 0.0,
        "by_priority": group_count(rows, "priority"),
        "by_region": group_count(rows, "region"),
        "by_product_area": group_count(rows, "product_area"),
        "by_status": group_count(rows, "status"),
        "by_root_cause": group_count(rows, "root_cause"),
        "by_owning_team": group_count(rows, "owning_team"),
        "by_site": group_count(rows, "site"),
        "by_opened_month": dict(sorted(Counter(str(row.get("opened_month", "Unknown")) for row in rows).items())),
    }

