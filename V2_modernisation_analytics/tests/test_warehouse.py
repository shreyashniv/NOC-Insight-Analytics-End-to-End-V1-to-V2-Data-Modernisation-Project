"""Migration, replacement and foreign-key verification for the SQLite model."""

from __future__ import annotations

import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path

from noc_insight.etl.transform import transform_row
from noc_insight.warehouse.migrate import apply_migrations, load_warehouse, validate_warehouse

from support import MIGRATIONS_PATH, raw_row, unresolved_raw_row


class WarehouseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary.name) / "warehouse.sqlite"
        self.rows = [
            transform_row(raw_row("NOC-930001"), run_id="v2-wh-001", source_row_number=2),
            transform_row(unresolved_raw_row("NOC-930002"), run_id="v2-wh-001", source_row_number=3),
        ]

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_migrations_are_hash_guarded_and_idempotent(self) -> None:
        first = apply_migrations(self.database, MIGRATIONS_PATH)
        second = apply_migrations(self.database, MIGRATIONS_PATH)
        self.assertEqual(first, ["001_core_warehouse", "002_analytical_views"])
        self.assertEqual(second, [])
        with closing(sqlite3.connect(self.database)) as connection:
            rows = connection.execute("SELECT version, length(sha256) FROM schema_migrations ORDER BY version").fetchall()
        self.assertEqual(rows, [("001_core_warehouse", 64), ("002_analytical_views", 64)])

    def test_load_is_deterministic_replacement_not_append(self) -> None:
        apply_migrations(self.database, MIGRATIONS_PATH)
        first = load_warehouse(self.database, self.rows, run_id="v2-wh-001")
        second = load_warehouse(self.database, self.rows, run_id="v2-wh-001")
        self.assertEqual(first["overall_status"], "PASS")
        self.assertEqual(second["overall_status"], "PASS")
        self.assertEqual(second["fact_rows"], 2)
        self.assertEqual(second["event_rows"], 3)
        self.assertEqual(second["snapshot_rows"], 2)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM fact_ticket").fetchone()[0], 2)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM vw_ticket_enriched").fetchone()[0], 2)

        replacement = [transform_row(
            raw_row("NOC-930003", region="East", site="EST-01"),
            run_id="v2-wh-002", source_row_number=2,
        )]
        result = load_warehouse(self.database, replacement, run_id="v2-wh-002")
        self.assertEqual(result["overall_status"], "PASS")
        self.assertEqual(result["fact_rows"], 1)
        self.assertEqual(result["fact_run_ids"], ["v2-wh-002"])
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("SELECT ticket_id FROM fact_ticket").fetchall(), [("NOC-930003",)])

    def test_foreign_key_damage_is_detected_as_failure(self) -> None:
        apply_migrations(self.database, MIGRATIONS_PATH)
        load_warehouse(self.database, self.rows, run_id="v2-wh-001")
        with closing(sqlite3.connect(self.database)) as connection:
            connection.execute("PRAGMA foreign_keys = OFF")
            connection.execute("UPDATE fact_ticket SET region_key = 999999 WHERE ticket_id = 'NOC-930001'")
            connection.commit()
        result = validate_warehouse(self.database, expected_rows=2, run_id="v2-wh-001")
        self.assertEqual(result["overall_status"], "FAIL")
        self.assertGreater(result["foreign_key_violation_count"], 0)


if __name__ == "__main__":
    unittest.main()
