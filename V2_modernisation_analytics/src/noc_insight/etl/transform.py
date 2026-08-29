"""Pure, versioned ticket transformation rules."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


TRANSFORMATION_VERSION = "2.0.0"

CURATED_FIELDS = [
    "ticket_id", "opened_at_utc", "resolved_at_utc", "opened_date", "opened_month", "day_of_week",
    "region", "site", "product_area", "priority", "status", "category", "root_cause", "owning_team",
    "source_channel", "customer_tier", "downtime_minutes", "customers_affected", "error_rate_pct",
    "response_minutes", "resolution_minutes", "resolution_hours", "sla_target_minutes", "sla_met_flag",
    "customer_sentiment", "security_incident_flag", "data_loss_flag", "critical_flag", "risk_flag",
    "high_impact_flag", "incident_severity", "impact_score", "source_system", "transformation_version",
    "v2_run_id", "source_row_number",
]


def parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "y"}:
        return True
    if normalized in {"0", "false", "no", "n"}:
        return False
    raise ValueError(f"Expected a Boolean value, received {value!r}")


def parse_utc(value: Any, *, required: bool) -> datetime | None:
    text = str(value or "").strip()
    if not text and not required:
        return None
    if not text:
        raise ValueError("Required UTC timestamp is blank")
    candidate = text.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(candidate)
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp must include a UTC offset: {text}")
    return parsed.astimezone(UTC)


def _integer(value: Any, field: str) -> int:
    try:
        parsed = float(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not parsed.is_integer():
        raise ValueError(f"{field} must be a whole number")
    return int(parsed)


def _optional_integer(value: Any, field: str) -> int | str:
    if value in (None, "") or not str(value).strip():
        return ""
    return _integer(value, field)


def _decimal(value: Any, field: str) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc


def severity_score(
    *, priority: str, downtime_minutes: float, customers_affected: int,
    error_rate_pct: float, security_incident: bool, data_loss: bool,
) -> float:
    """Return a stable 0-100 score whose differently scaled inputs are normalised."""

    priority_component = {"P1": 40.0, "P2": 25.0, "P3": 15.0, "P4": 5.0}.get(priority, 0.0)
    downtime_component = min(max(downtime_minutes, 0.0) / 480.0, 1.0) * 20.0
    customer_component = min(max(customers_affected, 0) / 10000.0, 1.0) * 15.0
    error_component = min(max(error_rate_pct, 0.0) / 10.0, 1.0) * 10.0
    safety_component = (10.0 if security_incident else 0.0) + (5.0 if data_loss else 0.0)
    return round(min(100.0, priority_component + downtime_component + customer_component + error_component + safety_component), 4)


def transform_row(raw: dict[str, Any], *, run_id: str, source_row_number: int) -> dict[str, Any]:
    opened = parse_utc(raw.get("opened_at_utc"), required=True)
    assert opened is not None
    resolved = parse_utc(raw.get("resolved_at_utc"), required=False)
    priority = str(raw.get("priority", "")).strip().upper()
    status = str(raw.get("status", "")).strip().title()
    downtime = _decimal(raw.get("downtime_minutes"), "downtime_minutes")
    customers = _integer(raw.get("customers_affected"), "customers_affected")
    error_rate = _decimal(raw.get("error_rate_pct"), "error_rate_pct")
    response = _integer(raw.get("response_minutes"), "response_minutes")
    resolution = _optional_integer(raw.get("resolution_minutes"), "resolution_minutes")
    sla_target = _integer(raw.get("sla_target_minutes"), "sla_target_minutes")
    security = parse_bool(raw.get("security_incident_flag"))
    data_loss = parse_bool(raw.get("data_loss_flag"))
    severity = severity_score(
        priority=priority,
        downtime_minutes=downtime,
        customers_affected=customers,
        error_rate_pct=error_rate,
        security_incident=security,
        data_loss=data_loss,
    )
    terminal = status in {"Resolved", "Closed"}
    if terminal and resolution == "":
        raise ValueError("resolution_minutes is required for a terminal ticket")
    sla_met: bool | str = int(resolution) <= sla_target if terminal else ""

    return {
        "ticket_id": str(raw.get("ticket_id", "")).strip(),
        "opened_at_utc": opened.isoformat().replace("+00:00", "Z"),
        "resolved_at_utc": resolved.isoformat().replace("+00:00", "Z") if resolved else "",
        "opened_date": opened.date().isoformat(),
        "opened_month": opened.strftime("%Y-%m"),
        "day_of_week": opened.strftime("%A"),
        "region": str(raw.get("region", "")).strip(),
        "site": str(raw.get("site", "")).strip(),
        "product_area": str(raw.get("product_area", "")).strip(),
        "priority": priority,
        "status": status,
        "category": str(raw.get("category", "")).strip(),
        "root_cause": str(raw.get("root_cause", "")).strip(),
        "owning_team": str(raw.get("owning_team", "")).strip(),
        "source_channel": str(raw.get("source_channel", "")).strip(),
        "customer_tier": str(raw.get("customer_tier", "")).strip(),
        "downtime_minutes": round(downtime, 4),
        "customers_affected": customers,
        "error_rate_pct": round(error_rate, 4),
        "response_minutes": response,
        "resolution_minutes": resolution,
        "resolution_hours": round(int(resolution) / 60.0, 4) if resolution != "" else "",
        "sla_target_minutes": sla_target,
        "sla_met_flag": sla_met,
        "customer_sentiment": str(raw.get("customer_sentiment", "")).strip().title() or "Unknown",
        "security_incident_flag": security,
        "data_loss_flag": data_loss,
        "critical_flag": priority == "P1" or security or data_loss,
        "risk_flag": security or data_loss or error_rate >= 5.0 or customers >= 5000,
        "high_impact_flag": severity >= 65.0 or downtime >= 240.0 or customers >= 10000,
        "incident_severity": severity,
        "impact_score": int(round(severity)),
        "source_system": str(raw.get("source_system", "")).strip(),
        "transformation_version": TRANSFORMATION_VERSION,
        "v2_run_id": run_id,
        "source_row_number": source_row_number,
    }


def transform_rows(rows: list[dict[str, Any]], *, run_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for number, raw in enumerate(rows, start=2):
        try:
            accepted.append(transform_row(raw, run_id=run_id, source_row_number=number))
        except (TypeError, ValueError) as exc:
            rejected.append({
                "ticket_id": str(raw.get("ticket_id", "")).strip(),
                "source_row_number": number,
                "rule_id": "TRN-001",
                "reason": str(exc),
                "v2_run_id": run_id,
            })
    return accepted, rejected
