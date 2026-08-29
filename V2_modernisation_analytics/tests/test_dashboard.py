"""Focused tests for the portable analytical dashboard."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path

from noc_insight.dashboard import DASHBOARD_VERSION, PAGE_TITLES, _resolution_bands, build_dashboard


FIELDS = [
    "ticket_id", "opened_at_utc", "resolved_at_utc", "opened_month", "day_of_week", "region", "site",
    "product_area", "priority", "status", "root_cause", "owning_team", "downtime_minutes",
    "customers_affected", "error_rate_pct", "resolution_minutes", "resolution_hours",
    "sla_target_minutes", "sla_met_flag", "security_incident_flag",
    "data_loss_flag", "critical_flag", "risk_flag", "high_impact_flag", "incident_severity",
    "v2_run_id",
]


def _row(ticket_id: str, **updates: object) -> dict[str, object]:
    value: dict[str, object] = {
        "ticket_id": ticket_id, "opened_at_utc": "2026-01-02T10:00:00Z",
        "resolved_at_utc": "2026-01-02T14:00:00Z", "opened_month": "2026-01", "day_of_week": "Monday",
        "region": "APAC", "site": "Mumbai", "product_area": "Network Core",
        "priority": "P2", "status": "Resolved", "root_cause": "Capacity",
        "owning_team": "Core Operations", "downtime_minutes": 30,
        "customers_affected": 120, "error_rate_pct": 2.5, "resolution_minutes": 240,
        "resolution_hours": 4, "sla_target_minutes": 480, "sla_met_flag": True,
        "security_incident_flag": False, "data_loss_flag": False,
        "critical_flag": False, "risk_flag": False, "high_impact_flag": False,
        "incident_severity": 42.5, "v2_run_id": "v2-test-001",
    }
    value.update(updates)
    return value


class DashboardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.csv_path = self.root / "curated.csv"
        rows = [
            _row("T-001", downtime_minutes=30.5, customers_affected=121),
            _row("T-002", region="EMEA", site="London", priority="P1", status="Open", resolved_at_utc="", resolution_hours="", sla_met_flag="", security_incident_flag=True, critical_flag=True, risk_flag=True, high_impact_flag=True, incident_severity=86),
            _row("T-003", region="North America", site="Toronto", product_area="Identity", priority="P3", root_cause="Configuration", customers_affected=6200, risk_flag=True, incident_severity=38),
            _row("T-004", opened_month="2026-02", region="LATAM", site="Sao Paulo", product_area="Edge", status="Closed", priority="P4", root_cause="Vendor", resolution_minutes=1680, resolution_hours=28, sla_met_flag=False, data_loss_flag=True, critical_flag=True, risk_flag=True, high_impact_flag=True, incident_severity=71),
        ]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def _build(self) -> tuple[dict[str, object], Path]:
        output = self.root / "dashboard"
        result = build_dashboard(
            self.csv_path, output,
            run_manifest={"run_id": "v2-test-001", "overall_status": "PASS", "source": {"row_count": 4, "sha256": "a" * 64}, "data_quality": {"status": "PASS", "passed": 18, "failed": 0}},
            comparison_summary={"comparison_run_id": "cmp-001", "overall_status": "PASS", "checks": [{"check_id": "PAR-001", "status": "PASS"}]},
        )
        return result, output

    def test_builds_eight_truthful_pages_and_inventory(self) -> None:
        result, output = self._build()
        manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
        data = json.loads((output / "dashboard_data.json").read_text(encoding="utf-8"))
        self.assertEqual(result["page_count"], 8)
        self.assertEqual(manifest["page_count"], 8)
        self.assertEqual(manifest["visual_count"], 24)
        self.assertEqual(manifest["dashboard_version"], "3.1.0")
        self.assertEqual(manifest["dashboard_version"], DASHBOARD_VERSION)
        self.assertEqual([page["title"] for page in manifest["pages"]], list(PAGE_TITLES))
        self.assertTrue(all(page["visuals"] for page in manifest["pages"]))
        self.assertTrue(all(page["summary"] for page in manifest["pages"]))
        self.assertTrue(all(page["decision_focus"] for page in manifest["pages"]))
        self.assertEqual(data["kpis"]["total_tickets"], 4)
        self.assertEqual(data["comparison"]["overall_status"], "PASS")
        self.assertEqual(manifest["comparison"]["comparison_run_id"], "cmp-001")
        self.assertEqual(manifest["comparison"]["overall_status"], "PASS")
        self.assertRegex(manifest["comparison"]["supplied_input_sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(manifest["synthetic_data"])
        self.assertFalse(manifest["production_realtime_claim"])
        self.assertFalse(manifest["power_bi_artifact_claim"])

    def test_html_is_accessible_self_contained_and_explicitly_disclosed(self) -> None:
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertEqual(document.count('<button role="tab"'), 8)
        self.assertEqual(document.count('<section role="tabpanel"'), 8)
        self.assertIn('aria-label="Dashboard screens"', document)
        self.assertIn('aria-label="Important data and operating disclosure"', document)
        self.assertIn('role="img"', document)
        self.assertIn("Synthetic-data demonstration", document)
        self.assertIn("not Power BI", document)
        self.assertIn("not a claim of production real-time monitoring", document)
        self.assertIn(".tabs{display:flex;flex-wrap:wrap", document)
        self.assertIn('class="control-room"', document)
        self.assertIn('data-dashboard-version="3.1.0"', document)
        self.assertIn("Service Intelligence Control Room", document)
        self.assertIn("Static governed evidence", document)
        self.assertIn('aria-label="Key performance indicators"', document)
        self.assertIn('aria-label="Decision context"', document)
        self.assertIn("@media(prefers-reduced-motion:reduce)", document)
        self.assertIn("@media print", document)
        self.assertIn(":focus-visible", document)
        self.assertIn("120.5", document)
        self.assertIn("196,890.5", document)
        for title in PAGE_TITLES:
            self.assertIn(title.replace("&", "&amp;"), document)
        self.assertIsNone(re.search(r'(?:src|href)=["\']https?://', document, flags=re.IGNORECASE))
        self.assertNotIn("@import", document.lower())
        self.assertNotIn("<iframe", document.lower())

    def test_professional_context_and_cohort_cadence_are_explicit(self) -> None:
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
        volume_page = next(page for page in manifest["pages"] if page["title"] == "Volume & Backlog")
        cadence_visual = next(visual for visual in volume_page["visuals"] if visual["visual_id"] == "volume-month")
        self.assertEqual(cadence_visual["type"], "cohort_weekday_heat_matrix")
        self.assertEqual(cadence_visual["source_fields"], ["day_of_week"])
        self.assertIn("Resolution share", document)
        self.assertIn("75.0%", document)
        self.assertIn("Largest priority group", document)
        self.assertIn("Peak observed month", document)
        self.assertIn("Observed weekday opening cadence", document)
        self.assertIn("Static extract only · no temporal trend inferred", document)
        self.assertIn("Monday: 4", document)
        self.assertNotIn('class="area-chart"', document)
        self.assertNotIn("forecast", document.lower())
        self.assertNotIn("projected", document.lower())

    def test_graphical_inventory_is_varied_truthful_and_accessible(self) -> None:
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
        visual_types = {
            visual["type"]
            for page in manifest["pages"]
            for visual in page["visuals"]
        }
        self.assertTrue(
            {
                "donut_composition", "lollipop_distribution", "pareto_composition",
                "heat_matrix", "heat_matrix_all_groups", "kpi_and_impact_scatter",
                "priority_status_heat_matrix", "double_radial_composition", "ticket_ratio_strip",
                "risk_threshold_bubble_scatter", "cohort_weekday_heat_matrix",
                "radial_evidence_panel", "segmented_evidence_bar", "evidence_table",
            }.issubset(visual_types)
        )
        self.assertGreaterEqual(document.count('class="sr-only chart-data"'), 10)
        self.assertIn('class="donut-chart"', document)
        self.assertIn('class="lollipop-chart"', document)
        self.assertIn('class="pareto-chart"', document)
        self.assertIn('class="matrix-chart"', document)
        self.assertIn('class="ticket-scatter"', document)
        self.assertIn('class="sla-rings"', document)
        self.assertIn('class="ratio-strip"', document)
        self.assertIn('class="comparison-bar"', document)
        self.assertIn("Observed association only · no causal inference", document)
        self.assertIn("Reference lines are rule inputs · other flags can trigger", document)
        self.assertIn("Each dot is one eligible ticket · vertical lane is decorative", document)
        self.assertIn("Columns = count · line = cumulative share", document)
        self.assertNotIn("live feed", document.lower())
        self.assertNotIn("streaming", document.lower())
        self.assertFalse(manifest["production_realtime_claim"])
        self.assertFalse(manifest["power_bi_artifact_claim"])

    def test_observed_weekday_cadence_explicitly_refuses_temporal_inference(self) -> None:
        rows = [
            _row("T-001", day_of_week="Monday"),
            _row("T-002", day_of_week="Monday"),
            _row("T-003", day_of_week="Tuesday"),
        ]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("Observed cohort cadence", document)
        self.assertIn("Static extract only · no temporal trend inferred", document)
        self.assertIn("Monday: 2", document)
        self.assertIn("Tuesday: 1", document)
        self.assertIn("Sunday: 0", document)

    def test_row_level_graphics_expose_exact_axes_thresholds_and_sla_math(self) -> None:
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("Each bubble is one ticket; x is error rate, y is customers affected", document)
        self.assertIn("The three highest-severity tickets use collision-spaced callouts", document)
        self.assertIn("in a dedicated right annotation rail", document)
        self.assertIn("5% error-rate reference", document)
        self.assertIn("5,000-customer reference", document)
        self.assertIn("other documented flags can also trigger risk", document)
        self.assertIn("Of 4 tickets, 3 are SLA eligible and 1 are not eligible", document)
        self.assertIn("Of eligible tickets, 2 met target and 1 missed target", document)
        self.assertIn("The reference line at one indicates the SLA target", document)
        self.assertIn("T-001 · 0.500× target", document)
        self.assertIn("T-004 · 3.500× target", document)
        self.assertIn("Priority × lifecycle status", document)

    def test_scatter_annotations_are_deterministic_and_collision_spaced(self) -> None:
        rows = [
            _row("T-HIGH-01", error_rate_pct=20, customers_affected=5000, downtime_minutes=60, incident_severity=99),
            _row("T-HIGH-02", error_rate_pct=20, customers_affected=5000, downtime_minutes=55, incident_severity=98),
            _row("T-HIGH-03", error_rate_pct=20, customers_affected=5000, downtime_minutes=50, incident_severity=97),
            _row("T-LOW-04", error_rate_pct=2, customers_affected=100, downtime_minutes=5, incident_severity=10),
        ]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

        def annotation_geometry(document: str, visual_id: str) -> list[tuple[str, float, float, float, float]]:
            figure = document.split(f'id="{visual_id}"', 1)[1].split("</figure>", 1)[0]
            matches = re.findall(
                r'class="scatter-annotation" data-ticket-id="([^"]+)" '
                r'data-bubble-x="([0-9.]+)" data-bubble-y="([0-9.]+)" '
                r'data-label-x="([0-9.]+)" data-label-y="([0-9.]+)"',
                figure,
            )
            self.assertEqual(figure.count('class="scatter-leader"'), 3)
            self.assertIn('data-annotation-spacing="25"', figure)
            return [
                (ticket_id, float(bubble_x), float(bubble_y), float(label_x), float(label_y))
                for ticket_id, bubble_x, bubble_y, label_x, label_y in matches
            ]

        _, output = self._build()
        first_document = (output / "index.html").read_text(encoding="utf-8")
        first = {
            visual_id: annotation_geometry(first_document, visual_id)
            for visual_id in ("executive-impact", "risk-chart")
        }
        for annotations in first.values():
            self.assertEqual(len(annotations), 3)
            self.assertEqual({item[0] for item in annotations}, {"T-HIGH-01", "T-HIGH-02", "T-HIGH-03"})
            label_ys = sorted(item[4] for item in annotations)
            self.assertTrue(all(next_y - y >= 24.99 for y, next_y in zip(label_ys, label_ys[1:])))
            self.assertEqual(len({item[4] for item in annotations}), 3)
            self.assertTrue(all(item[3] - item[1] >= 20 for item in annotations))

        _, output = self._build()
        second_document = (output / "index.html").read_text(encoding="utf-8")
        second = {
            visual_id: annotation_geometry(second_document, visual_id)
            for visual_id in ("executive-impact", "risk-chart")
        }
        self.assertEqual(first, second)

    def test_evidence_page_pairs_graphical_proof_with_exact_tables(self) -> None:
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertEqual(document.count('class="visual proof-panel"'), 1)
        self.assertEqual(document.count('class="visual comparison-proof"'), 1)
        self.assertIn("18/18", document)
        self.assertIn("RULES PASSED", document)
        self.assertGreaterEqual(document.count('class="proof-table"'), 2)

    def test_missing_root_cause_is_labelled_not_supplied(self) -> None:
        rows = [_row("T-001", root_cause=""), _row("T-002", root_cause="Capacity")]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        data = json.loads((output / "dashboard_data.json").read_text(encoding="utf-8"))
        self.assertEqual(data["groupings"]["root_cause"]["Not supplied"], 1)
        self.assertIn("Not supplied: 1", document)

    def test_site_chart_renders_all_sixteen_governed_sites(self) -> None:
        rows = [
            _row(
                f"T-{index:03d}",
                region=("East", "North", "South", "West")[(index - 1) // 4],
                site=f"SITE-{index:02d}",
            )
            for index in range(1, 17)
        ]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        _, output = self._build()
        document = (output / "index.html").read_text(encoding="utf-8")
        site_chart = document.split('id="site-chart"', 1)[1].split("</figure>", 1)[0]
        self.assertEqual(site_chart.count('class="matrix-cell"'), 16)
        self.assertIn("All 16 groups · intensity encodes count", site_chart)
        self.assertIn("All 16 sites", document)
        self.assertIn("no Top-N suppression", document)
        for index in range(1, 17):
            self.assertIn(f"SITE-{index:02d}: 1", document)

    def test_missing_optional_evidence_never_becomes_pass(self) -> None:
        output = self.root / "dashboard-no-evidence"
        build_dashboard(self.csv_path, output)
        data = json.loads((output / "dashboard_data.json").read_text(encoding="utf-8"))
        manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertEqual(data["data_quality"]["status"], "not-supplied")
        self.assertEqual(data["comparison"]["overall_status"], "not-supplied")
        self.assertIn('<strong class="caution">not-supplied</strong>', document)
        self.assertIn('<span class="value-chip value-chip--neutral">not-supplied</span>', document)
        self.assertNotIn('<strong class="good">not-supplied</strong>', document)
        self.assertEqual(
            manifest["comparison"],
            {
                "comparison_run_id": "not-supplied",
                "overall_status": "not-supplied",
                "supplied_input_sha256": "not-supplied",
            },
        )

    def test_comparison_file_hash_binds_exact_supplied_bytes(self) -> None:
        comparison_path = self.root / "comparison_manifest.json"
        comparison_path.write_text(
            json.dumps(
                {"comparison_id": "cmp-file-001", "status": "PASS", "result_counts": {"PASS": 10}},
                indent=3,
            ) + "\n",
            encoding="utf-8",
        )
        output = self.root / "dashboard-file-comparison"
        build_dashboard(self.csv_path, output, comparison_summary=comparison_path)
        manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["comparison"]["comparison_run_id"], "cmp-file-001")
        self.assertEqual(manifest["comparison"]["overall_status"], "PASS")
        self.assertEqual(
            manifest["comparison"]["supplied_input_sha256"],
            hashlib.sha256(comparison_path.read_bytes()).hexdigest(),
        )

    def test_dq_status_counts_are_rendered_as_rule_counts(self) -> None:
        output = self.root / "dashboard-status-counts"
        build_dashboard(
            self.csv_path,
            output,
            run_manifest={"overall_status": "PASS", "data_quality": {"overall_status": "PASS", "status_counts": {"PASS": 17, "FAIL": 0}}},
        )
        data = json.loads((output / "dashboard_data.json").read_text(encoding="utf-8"))
        self.assertEqual(data["data_quality"]["passed"], 17)
        self.assertEqual(data["data_quality"]["failed"], 0)

    def test_governed_not_applicable_comparison_checks_are_visible(self) -> None:
        output = self.root / "dashboard-not-applicable"
        build_dashboard(
            self.csv_path,
            output,
            comparison_summary={"comparison_id": "cmp-test", "status": "PASS", "result_counts": {"PASS": 288, "NOT_APPLICABLE": 4}},
        )
        data = json.loads((output / "dashboard_data.json").read_text(encoding="utf-8"))
        self.assertEqual(data["comparison"]["checks_total"], 292)
        self.assertEqual(data["comparison"]["checks_not_applicable"], 4)
        self.assertEqual(data["comparison"]["checks_not_evaluated"], 0)
        document = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn('<th scope="row">Not applicable</th><td>4</td>', document)
        self.assertIn('<th scope="row">Not evaluated</th><td>0</td>', document)
        self.assertIn('aria-label="Passed: 288, 98.6 percent"', document)
        self.assertIn('aria-label="Not applicable: 4, 1.4 percent"', document)
        self.assertIn(
            "Comparison outcomes. Passed: 288, Failed: 0, Not applicable: 4, Not evaluated: 0",
            document,
        )

    def test_resolution_band_boundaries_are_explicit_and_stable(self) -> None:
        rows = [
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "3.999"},
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "4"},
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "11.999"},
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "12"},
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "23.999"},
            {"resolved_at_utc": "2026-01-01T00:00:00Z", "resolution_hours": "24"},
            {"resolved_at_utc": "", "resolution_hours": ""},
        ]
        self.assertEqual(
            _resolution_bands(rows),
            {
                "Under 4h": 1,
                "4 to <12h": 2,
                "12 to <24h": 2,
                "24h+": 1,
                "Open / unresolved": 1,
            },
        )


if __name__ == "__main__":
    unittest.main()
