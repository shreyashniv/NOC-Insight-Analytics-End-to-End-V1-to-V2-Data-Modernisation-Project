"""Small deterministic records shared by the V2 unit and integration tests."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parent
SETTINGS_PATH = PROJECT_ROOT / "config" / "settings.toml"
CONTRACT_PATH = PROJECT_ROOT / "config" / "curated_ticket_contract.yaml"
RULES_PATH = PROJECT_ROOT / "config" / "data_quality.yaml"
MIGRATIONS_PATH = PROJECT_ROOT / "sql" / "migrations"

RAW_FIELDS = [
    "ticket_id", "opened_at_utc", "resolved_at_utc", "region", "site",
    "product_area", "priority", "status", "category", "root_cause",
    "owning_team", "source_channel", "customer_tier", "downtime_minutes",
    "customers_affected", "error_rate_pct", "response_minutes",
    "resolution_minutes", "sla_target_minutes", "customer_sentiment",
    "security_incident_flag", "data_loss_flag", "source_system",
]


def raw_row(ticket_id: str = "NOC-900001", **updates: Any) -> dict[str, Any]:
    """Return one contract-valid resolved synthetic source record."""

    row: dict[str, Any] = {
        "ticket_id": ticket_id,
        "opened_at_utc": "2026-01-02T10:00:00Z",
        "resolved_at_utc": "2026-01-02T12:00:00Z",
        "region": "North",
        "site": "NTH-01",
        "product_area": "Core Network",
        "priority": "P2",
        "status": "Resolved",
        "category": "Availability",
        "root_cause": "Hardware",
        "owning_team": "Core Ops",
        "source_channel": "Monitoring",
        "customer_tier": "Enterprise",
        "downtime_minutes": "30",
        "customers_affected": "120",
        "error_rate_pct": "1.5",
        "response_minutes": "15",
        "resolution_minutes": "120",
        "sla_target_minutes": "240",
        "customer_sentiment": "Neutral",
        "security_incident_flag": "false",
        "data_loss_flag": "false",
        "source_system": "synthetic_noc_lab",
    }
    row.update(updates)
    return row


def unresolved_raw_row(ticket_id: str = "NOC-900002", **updates: Any) -> dict[str, Any]:
    row = raw_row(
        ticket_id,
        status="Open",
        resolved_at_utc="",
        resolution_minutes="",
        root_cause="",
    )
    row.update(updates)
    return row


def write_source_csv(path: Path, rows: Iterable[dict[str, Any]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RAW_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return path

