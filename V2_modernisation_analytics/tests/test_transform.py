"""Unit tests for typed, deterministic V2 transformation rules."""

from __future__ import annotations

import unittest

from noc_insight.etl.transform import (
    CURATED_FIELDS,
    TRANSFORMATION_VERSION,
    parse_bool,
    severity_score,
    transform_row,
    transform_rows,
)

from support import raw_row, unresolved_raw_row


class TransformTests(unittest.TestCase):
    def test_resolved_row_has_exact_formula_and_lineage(self) -> None:
        result = transform_row(raw_row(), run_id="v2-unit-001", source_row_number=2)
        expected_severity = 25.0 + (30.0 / 480.0 * 20.0) + (120 / 10000.0 * 15.0) + (1.5 / 10.0 * 10.0)

        self.assertEqual(list(result), CURATED_FIELDS)
        self.assertAlmostEqual(result["incident_severity"], expected_severity, places=4)
        self.assertEqual(result["impact_score"], round(expected_severity))
        self.assertEqual(result["resolution_hours"], 2.0)
        self.assertTrue(result["sla_met_flag"])
        self.assertFalse(result["critical_flag"])
        self.assertFalse(result["risk_flag"])
        self.assertFalse(result["high_impact_flag"])
        self.assertEqual(result["opened_date"], "2026-01-02")
        self.assertEqual(result["opened_month"], "2026-01")
        self.assertEqual(result["day_of_week"], "Friday")
        self.assertEqual(result["transformation_version"], TRANSFORMATION_VERSION)
        self.assertEqual(result["v2_run_id"], "v2-unit-001")
        self.assertEqual(result["source_row_number"], 2)

    def test_unresolved_lifecycle_fields_remain_explicitly_not_applicable(self) -> None:
        result = transform_row(unresolved_raw_row(), run_id="v2-unit-002", source_row_number=3)
        self.assertEqual(result["resolved_at_utc"], "")
        self.assertEqual(result["resolution_minutes"], "")
        self.assertEqual(result["resolution_hours"], "")
        self.assertEqual(result["sla_met_flag"], "")

    def test_risk_critical_and_high_impact_truth_rules(self) -> None:
        result = transform_row(
            raw_row(
                priority="P1",
                downtime_minutes="300",
                customers_affected="12000",
                error_rate_pct="7.5",
                security_incident_flag="yes",
                data_loss_flag="1",
            ),
            run_id="v2-unit-003",
            source_row_number=2,
        )
        self.assertTrue(result["critical_flag"])
        self.assertTrue(result["risk_flag"])
        self.assertTrue(result["high_impact_flag"])
        self.assertEqual(result["incident_severity"], severity_score(
            priority="P1", downtime_minutes=300, customers_affected=12000,
            error_rate_pct=7.5, security_incident=True, data_loss=True,
        ))

    def test_boolean_parser_is_strict(self) -> None:
        for value in (True, "true", "YES", "1", "y"):
            self.assertTrue(parse_bool(value))
        for value in (False, "false", "NO", "0", "n"):
            self.assertFalse(parse_bool(value))
        for value in ("truthy", "", None, 2):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_bool(value)

    def test_invalid_numeric_and_boolean_values_are_quarantined(self) -> None:
        rows = [
            raw_row("NOC-900011", customers_affected="1.2"),
            raw_row("NOC-900012", error_rate_pct="not-a-number"),
            raw_row("NOC-900013", security_incident_flag="sometimes"),
        ]
        accepted, rejected = transform_rows(rows, run_id="v2-unit-negative")
        self.assertEqual(accepted, [])
        self.assertEqual(len(rejected), 3)
        self.assertTrue(all(item["rule_id"] == "TRN-001" for item in rejected))
        self.assertEqual([item["source_row_number"] for item in rejected], [2, 3, 4])

    def test_terminal_ticket_requires_resolution_minutes(self) -> None:
        accepted, rejected = transform_rows(
            [raw_row(resolution_minutes="")], run_id="v2-unit-terminal"
        )
        self.assertEqual(accepted, [])
        self.assertEqual(len(rejected), 1)
        self.assertIn("resolution_minutes is required", rejected[0]["reason"])


if __name__ == "__main__":
    unittest.main()
