"""Dependency-free integrity tests for the committed canonical ticket fixture."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "data" / "contracts" / "tickets_source.schema.json"
DATA_PATH = ROOT / "data" / "sample" / "canonical_ticket_snapshot.csv"
SUMS_PATH = ROOT / "data" / "sample" / "SHA256SUMS"
GENERATOR_PATH = ROOT / "scripts" / "generate_canonical_fixture.py"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class SourceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        with DATA_PATH.open(newline="", encoding="utf-8-sig") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_contract_and_fixture_have_exact_columns(self) -> None:
        self.assertGreater(len(self.rows), 0)
        self.assertEqual(list(self.rows[0]), self.contract["required"])
        self.assertFalse(self.contract["additionalProperties"])

    def test_ticket_grain_and_shared_values(self) -> None:
        ids = [row["ticket_id"] for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        pattern = re.compile(self.contract["properties"]["ticket_id"]["pattern"])
        self.assertTrue(all(pattern.fullmatch(ticket_id) for ticket_id in ids))
        for row in self.rows:
            self.assertGreaterEqual(float(row["downtime_minutes"]), 0)
            self.assertGreaterEqual(int(row["customers_affected"]), 0)
            self.assertIn(row["priority"], {"P1", "P2", "P3", "P4"})
            self.assertIn(row["security_incident_flag"], {"true", "false"})
            self.assertEqual(row["source_system"], "synthetic_noc_lab")

    def test_lifecycle_nulls_are_consistent(self) -> None:
        for row in self.rows:
            if row["status"] in {"Resolved", "Closed"}:
                self.assertTrue(row["resolved_at_utc"])
                self.assertTrue(row["resolution_minutes"])
            else:
                self.assertEqual(row["resolved_at_utc"], "")
                self.assertEqual(row["resolution_minutes"], "")

    def test_checksums_bind_contract_and_fixture(self) -> None:
        expected = {}
        for line in SUMS_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip():
                digest, name = line.split("  ", 1)
                expected[name] = digest
        self.assertEqual(expected["canonical_ticket_snapshot.csv"], sha256(DATA_PATH))
        self.assertEqual(expected["../contracts/tickets_source.schema.json"], sha256(CONTRACT_PATH))

    def test_generator_verify_mode_passes_without_writing(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GENERATOR_PATH), "--verify"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertIn("32 deterministic synthetic rows", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
