"""Tests for governed KPI and percentile calculations."""

from __future__ import annotations

import unittest

from noc_insight.metrics import calculate_metrics, group_count, percentile


class MetricsTests(unittest.TestCase):
    def test_percentile_uses_linear_interpolation_and_handles_edges(self) -> None:
        self.assertEqual(percentile([], 0.9), 0.0)
        self.assertEqual(percentile([7], 0.9), 7.0)
        self.assertEqual(percentile([1, 2, 3, 4], 0.5), 2.5)
        self.assertAlmostEqual(percentile([1, 2, 3, 4], 0.9), 3.7)

    def test_metrics_separate_resolved_backlog_and_sla_population(self) -> None:
        rows = [
            {"status": "Resolved", "downtime_minutes": 10, "customers_affected": 100,
             "resolution_hours": 1, "incident_severity": 20, "critical_flag": True,
             "risk_flag": False, "high_impact_flag": False, "sla_met_flag": True,
             "priority": "P1", "region": "North", "product_area": "Core",
             "root_cause": "Hardware", "owning_team": "Core Ops", "site": "NTH-01",
             "opened_month": "2026-01"},
            {"status": "Closed", "downtime_minutes": 30, "customers_affected": 200,
             "resolution_hours": 5, "incident_severity": 60, "critical_flag": False,
             "risk_flag": True, "high_impact_flag": True, "sla_met_flag": False,
             "priority": "P2", "region": "South", "product_area": "Cloud",
             "root_cause": "Software", "owning_team": "Cloud Ops", "site": "STH-01",
             "opened_month": "2026-01"},
            {"status": "Open", "downtime_minutes": 20, "customers_affected": 50,
             "resolution_hours": "", "incident_severity": 40, "critical_flag": False,
             "risk_flag": False, "high_impact_flag": False, "sla_met_flag": "",
             "priority": "P2", "region": "North", "product_area": "Cloud",
             "root_cause": "Unknown", "owning_team": "Cloud Ops", "site": "NTH-01",
             "opened_month": "2026-02"},
        ]
        metrics = calculate_metrics(rows)
        self.assertEqual(metrics["total_tickets"], 3)
        self.assertEqual(metrics["resolved_tickets"], 2)
        self.assertEqual(metrics["backlog_tickets"], 1)
        self.assertEqual(metrics["critical_count"], 1)
        self.assertEqual(metrics["risk_count"], 1)
        self.assertEqual(metrics["high_impact_count"], 1)
        self.assertEqual(metrics["sla_eligible_count"], 2)
        self.assertEqual(metrics["sla_met_count"], 1)
        self.assertEqual(metrics["sla_compliance_rate"], 0.5)
        self.assertEqual(metrics["average_resolution_hours"], 3.0)
        self.assertEqual(metrics["p50_resolution_hours"], 3.0)
        self.assertEqual(metrics["p90_resolution_hours"], 4.6)
        self.assertEqual(metrics["total_downtime_minutes"], 60)
        self.assertEqual(metrics["customers_affected"], 350)
        self.assertEqual(metrics["customer_minutes_impacted"], 8000)
        self.assertEqual(metrics["by_region"], {"North": 2, "South": 1})

    def test_empty_population_has_explicit_zero_metrics(self) -> None:
        result = calculate_metrics([])
        self.assertEqual(result["total_tickets"], 0)
        self.assertEqual(result["critical_rate"], 0.0)
        self.assertEqual(result["sla_compliance_rate"], 0.0)
        self.assertEqual(result["by_priority"], {})

    def test_group_count_is_stably_sorted_by_count_then_label(self) -> None:
        rows = [{"region": "West"}, {"region": "East"}, {"region": "West"}, {"region": "North"}]
        self.assertEqual(list(group_count(rows, "region")), ["West", "East", "North"])


if __name__ == "__main__":
    unittest.main()
