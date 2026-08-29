"""Focused unit tests for independent schema, row, KPI, and approval rules."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


COMPARISON_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = COMPARISON_DIR.parent
sys.path.insert(0, str(COMPARISON_DIR / "scripts"))
from comparison_engine import DEFAULT_CONFIG, compare_kpis, compare_rows, load_csv, load_json  # noqa: E402


class ComparisonEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = load_json(DEFAULT_CONFIG)
        cls.v1_fields, cls.v1_rows = load_csv(REPO_ROOT / "V1_operational_baseline" / "expected_results" / "tickets_projection.csv")
        cls.v2_fields, cls.v2_rows = load_csv(REPO_ROOT / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv")

    def test_perfect_shared_rows_and_kpis_pass(self) -> None:
        schema, rows = compare_rows(self.v1_fields, self.v1_rows, self.v2_fields, self.v2_rows, self.config, [])
        kpis = compare_kpis(self.v1_rows, self.v2_rows, self.config, [])
        self.assertEqual(len(schema), 6)
        self.assertEqual(len(rows), 192)
        self.assertEqual(len(kpis), 29)
        self.assertFalse(any(item["status"] == "FAIL" for item in [*schema, *rows, *kpis]))
        region_priority = next(item for item in kpis if item["kpi_id"] == "TICKETS_BY_REGION_PRIORITY")
        self.assertEqual(region_priority["dimensions"], "region|priority")

    def test_exact_active_approval_covers_only_its_difference(self) -> None:
        changed = copy.deepcopy(self.v2_rows)
        changed[0]["product_area"] = "Cloud"
        key = f"{changed[0]['ticket_id']}|product_area"
        approvals = [{
            "approval_id": "ADR-TEST-001", "scope": "row", "rule_id": "PAR-005",
            "key": key, "status": "APPROVED", "rationale": "Test only",
            "expected_impact": "One field", "approver_role": "Test Owner",
            "approved_at_utc": "2026-08-18T00:00:00Z", "expires_on": "2099-01-01",
            "expired": False, "used_by": [],
        }]
        _, rows = compare_rows(self.v1_fields, self.v1_rows, self.v2_fields, changed, self.config, approvals)
        covered = [item for item in rows if item["status"] == "APPROVED_DIFFERENCE"]
        self.assertEqual(len(covered), 1)
        self.assertEqual(covered[0]["approval_id"], "ADR-TEST-001")
        self.assertFalse(any(item["status"] == "FAIL" for item in rows))
        self.assertEqual(approvals[0]["used_by"], [f"row:PAR-005:{key}"])

    def test_authoritative_par_catalogue_is_exact_and_ordered(self) -> None:
        self.assertEqual(
            [item["rule_id"] for item in self.config["par_rules"]],
            [f"PAR-{index:03d}" for index in range(1, 11)],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
