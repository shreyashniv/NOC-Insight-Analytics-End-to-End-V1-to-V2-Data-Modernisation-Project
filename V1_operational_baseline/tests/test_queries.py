"""Regression tests for the frozen V1 schema and report SQL."""

from __future__ import annotations

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path


V1_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V1_DIR / "scripts"))
from baseline_core import DEFAULT_SOURCE, SCHEMA_PATH, connect_and_load, export_results, validate_and_project  # noqa: E402


class QueryRegressionTests(unittest.TestCase):
    def test_schema_rejects_invalid_values(self) -> None:
        connection = sqlite3.connect(":memory:")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        with self.assertRaises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO tickets VALUES ('bad', 'North', 'Cloud', 'P1', 1, 1)")
        with self.assertRaises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO tickets VALUES ('NOC-900001', 'North', 'Cloud', 'P5', 1, 1)")
        with self.assertRaises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO tickets VALUES ('NOC-900002', 'North', 'Cloud', 'P1', -1, 1)")
        connection.close()

    def test_queries_match_reviewed_exports(self) -> None:
        rows = validate_and_project(DEFAULT_SOURCE)
        with tempfile.TemporaryDirectory(prefix="noc-v1-test-") as temporary:
            temp = Path(temporary)
            connection = connect_and_load(temp / "baseline.sqlite3", rows)
            try:
                generated = export_results(connection, temp / "results")
            finally:
                connection.close()
            for name, path in generated.items():
                expected = V1_DIR / "expected_results" / f"{name}.csv"
                self.assertEqual(path.read_bytes(), expected.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)

