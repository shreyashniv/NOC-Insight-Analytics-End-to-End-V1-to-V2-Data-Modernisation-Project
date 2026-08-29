"""Versioned migration, deterministic load and warehouse validation."""

from __future__ import annotations

from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
import sqlite3
from typing import Any, Iterable

from .connection import warehouse_connection


DIMENSIONS = {
    "dim_region": ("region_key", "region_name"),
    "dim_site": ("site_key", "site_name"),
    "dim_product_area": ("product_area_key", "product_area_name"),
    "dim_priority": ("priority_key", "priority_code"),
    "dim_status": ("status_key", "status_name"),
    "dim_category": ("category_key", "category_name"),
    "dim_root_cause": ("root_cause_key", "root_cause_name"),
    "dim_team": ("team_key", "team_name"),
    "dim_customer_tier": ("customer_tier_key", "customer_tier_name"),
}


def _migration_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def apply_migrations(database_path: str | Path, migrations_dir: str | Path) -> list[str]:
    applied: list[str] = []
    migration_paths = sorted(Path(migrations_dir).glob("*.sql"))
    if not migration_paths:
        raise ValueError(f"No SQL migrations found in {migrations_dir}")
    with warehouse_connection(database_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, sha256 TEXT NOT NULL, applied_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        for migration in migration_paths:
            version = migration.stem
            digest = _migration_hash(migration)
            existing = connection.execute("SELECT sha256 FROM schema_migrations WHERE version = ?", (version,)).fetchone()
            if existing:
                if existing["sha256"] != digest:
                    raise ValueError(f"Applied migration changed on disk: {migration.name}")
                continue
            connection.executescript(migration.read_text(encoding="utf-8"))
            connection.execute("INSERT INTO schema_migrations(version, sha256) VALUES (?, ?)", (version, digest))
            connection.commit()
            applied.append(version)
    return applied


def _date_key(text: str) -> int:
    return int(text.replace("-", ""))


def _insert_dates(connection: sqlite3.Connection, values: Iterable[str]) -> None:
    for text in sorted(set(value for value in values if value)):
        parsed = date.fromisoformat(text)
        connection.execute(
            """
            INSERT OR IGNORE INTO dim_date(
                date_key, date_iso, year_number, month_number, month_name,
                day_number, day_of_week, day_of_week_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _date_key(text), text, parsed.year, parsed.month, parsed.strftime("%B"),
                parsed.day, parsed.strftime("%A"), parsed.isoweekday(),
            ),
        )


def _dimension_key(connection: sqlite3.Connection, table: str, key_column: str, value_column: str, value: str) -> int:
    connection.execute(f"INSERT OR IGNORE INTO {table}({value_column}) VALUES (?)", (value or "Unknown",))
    row = connection.execute(f"SELECT {key_column} FROM {table} WHERE {value_column} = ?", (value or "Unknown",)).fetchone()
    if row is None:
        raise RuntimeError(f"Unable to resolve dimension value {table}.{value_column}={value!r}")
    return int(row[0])


def load_warehouse(database_path: str | Path, rows: list[dict[str, Any]], *, run_id: str) -> dict[str, Any]:
    with warehouse_connection(database_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        try:
            connection.execute("DELETE FROM fact_ticket_daily_snapshot")
            connection.execute("DELETE FROM fact_ticket_event")
            connection.execute("DELETE FROM fact_ticket")
            for table in DIMENSIONS:
                connection.execute(f"DELETE FROM {table} WHERE rowid <> 0")
            connection.execute("DELETE FROM dim_date")

            for table, (key_column, value_column) in DIMENSIONS.items():
                connection.execute(f"INSERT OR IGNORE INTO {table}({key_column}, {value_column}) VALUES (0, 'Unknown')")

            dates = [str(row["opened_date"]) for row in rows]
            dates.extend(str(row["resolved_at_utc"])[:10] for row in rows if row.get("resolved_at_utc"))
            _insert_dates(connection, dates)
            snapshot_date = max(dates) if dates else date.today().isoformat()
            _insert_dates(connection, [snapshot_date])
            snapshot_date_key = _date_key(snapshot_date)

            fact_insert = """
                INSERT INTO fact_ticket(
                    ticket_id, opened_date_key, resolved_date_key, region_key, site_key,
                    product_area_key, priority_key, status_key, category_key, root_cause_key,
                    team_key, customer_tier_key, source_channel, downtime_minutes,
                    customers_affected, error_rate_pct, response_minutes, resolution_minutes,
                    sla_target_minutes, sla_met_flag, security_incident_flag, data_loss_flag,
                    critical_flag, risk_flag, high_impact_flag, incident_severity, impact_score,
                    source_system, v2_run_id, source_row_number
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """

            for row in rows:
                keys = {
                    name: _dimension_key(connection, table, key_col, value_col, str(row[name]))
                    for name, table, key_col, value_col in [
                        ("region", "dim_region", "region_key", "region_name"),
                        ("site", "dim_site", "site_key", "site_name"),
                        ("product_area", "dim_product_area", "product_area_key", "product_area_name"),
                        ("priority", "dim_priority", "priority_key", "priority_code"),
                        ("status", "dim_status", "status_key", "status_name"),
                        ("category", "dim_category", "category_key", "category_name"),
                        ("root_cause", "dim_root_cause", "root_cause_key", "root_cause_name"),
                        ("owning_team", "dim_team", "team_key", "team_name"),
                        ("customer_tier", "dim_customer_tier", "customer_tier_key", "customer_tier_name"),
                    ]
                }
                resolved_key = _date_key(str(row["resolved_at_utc"])[:10]) if row.get("resolved_at_utc") else None
                connection.execute(
                    fact_insert,
                    (
                        row["ticket_id"], _date_key(str(row["opened_date"])), resolved_key,
                        keys["region"], keys["site"], keys["product_area"], keys["priority"], keys["status"],
                        keys["category"], keys["root_cause"], keys["owning_team"], keys["customer_tier"],
                        row["source_channel"], row["downtime_minutes"], row["customers_affected"],
                        row["error_rate_pct"], row["response_minutes"], None if row["resolution_minutes"] == "" else row["resolution_minutes"],
                        row["sla_target_minutes"], None if row["sla_met_flag"] == "" else int(bool(row["sla_met_flag"])),
                        int(bool(row["security_incident_flag"])), int(bool(row["data_loss_flag"])),
                        int(bool(row["critical_flag"])), int(bool(row["risk_flag"])), int(bool(row["high_impact_flag"])),
                        row["incident_severity"], row["impact_score"], row["source_system"], run_id, row["source_row_number"],
                    ),
                )
                ticket_key = int(connection.execute("SELECT ticket_key FROM fact_ticket WHERE ticket_id = ?", (row["ticket_id"],)).fetchone()[0])
                connection.execute(
                    "INSERT INTO fact_ticket_event(ticket_key, event_type, event_timestamp_utc, v2_run_id) VALUES (?, 'Opened', ?, ?)",
                    (ticket_key, row["opened_at_utc"], run_id),
                )
                if row.get("resolved_at_utc"):
                    connection.execute(
                        "INSERT INTO fact_ticket_event(ticket_key, event_type, event_timestamp_utc, v2_run_id) VALUES (?, 'Resolved', ?, ?)",
                        (ticket_key, row["resolved_at_utc"], run_id),
                    )
                connection.execute(
                    "INSERT INTO fact_ticket_daily_snapshot(snapshot_date_key, ticket_key, status_key, open_flag, v2_run_id) VALUES (?, ?, ?, ?, ?)",
                    (snapshot_date_key, ticket_key, keys["status"], int(str(row["status"]) not in {"Resolved", "Closed"}), run_id),
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
    return validate_warehouse(database_path, expected_rows=len(rows), run_id=run_id)


def validate_warehouse(database_path: str | Path, *, expected_rows: int, run_id: str) -> dict[str, Any]:
    with warehouse_connection(database_path) as connection:
        fk_violations = [dict(row) for row in connection.execute("PRAGMA foreign_key_check").fetchall()]
        fact_count = int(connection.execute("SELECT COUNT(*) FROM fact_ticket").fetchone()[0])
        distinct_count = int(connection.execute("SELECT COUNT(DISTINCT ticket_id) FROM fact_ticket").fetchone()[0])
        event_count = int(connection.execute("SELECT COUNT(*) FROM fact_ticket_event").fetchone()[0])
        snapshot_count = int(connection.execute("SELECT COUNT(*) FROM fact_ticket_daily_snapshot").fetchone()[0])
        run_ids = [str(row[0]) for row in connection.execute("SELECT DISTINCT v2_run_id FROM fact_ticket").fetchall()]
        status = "PASS" if not fk_violations and fact_count == expected_rows == distinct_count and run_ids == [run_id] else "FAIL"
        return {
            "artifact_type": "machine-generated-current-evidence",
            "overall_status": status,
            "expected_fact_rows": expected_rows,
            "fact_rows": fact_count,
            "distinct_ticket_ids": distinct_count,
            "event_rows": event_count,
            "snapshot_rows": snapshot_count,
            "foreign_key_violation_count": len(fk_violations),
            "foreign_key_violations": fk_violations[:20],
            "fact_run_ids": run_ids,
        }
