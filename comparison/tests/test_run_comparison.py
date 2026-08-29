"""End-to-end test for immutable comparison evidence generation."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


COMPARISON_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = COMPARISON_DIR.parent
sys.path.insert(0, str(COMPARISON_DIR / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "V1_operational_baseline" / "scripts"))
from baseline_core import run_baseline  # noqa: E402
from comparison_engine import ComparisonError, run_comparison, sha256  # noqa: E402


class RunComparisonTests(unittest.TestCase):
    def test_complete_comparison_is_pass_and_immutable(self) -> None:
        source = REPO_ROOT / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"
        with tempfile.TemporaryDirectory(prefix="noc-comparison-test-") as temporary:
            root = Path(temporary)
            v1 = run_baseline(source, root / "v1-runs")
            v2 = root / "v2-run"
            (v2 / "data").mkdir(parents=True)
            (v2 / "dashboard").mkdir(parents=True)

            with source.open(newline="", encoding="utf-8-sig") as handle:
                source_rows = list(csv.DictReader(handle))
            severity_by_id = {
                row["ticket_id"]: Decimal("0.5") * Decimal(row["downtime_minutes"])
                + Decimal("0.3") * Decimal(row["customers_affected"])
                + Decimal("0.2") * Decimal(row["error_rate_pct"])
                for row in source_rows
            }
            mean_severity = sum(severity_by_id.values()) / Decimal(len(severity_by_id))
            derived_fields = ["incident_severity", "critical_flag", "risk_flag", "high_impact_flag"]
            curated = v2 / "data" / "curated_tickets.csv"
            with curated.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[*source_rows[0], *derived_fields], lineterminator="\n")
                writer.writeheader()
                for source_row in source_rows:
                    row = dict(source_row)
                    severity = severity_by_id[row["ticket_id"]]
                    row.update({
                        "incident_severity": format(severity, "f"),
                        "critical_flag": str(row["priority"] == "P1").lower(),
                        "risk_flag": str(row["security_incident_flag"] == "true" or row["data_loss_flag"] == "true").lower(),
                        "high_impact_flag": str(severity > mean_severity).lower(),
                    })
                    writer.writerow(row)

            source_hash = sha256(source)
            (v2 / "run_manifest.json").write_text(json.dumps({
                "schema_version": "2.0.0",
                "artifact_type": "machine-generated-current-evidence",
                "v2_run_id": "v2-test",
                "overall_status": "PASS",
                "source": {"sha256": source_hash, "row_count": len(source_rows)},
                "rows": {"source": len(source_rows), "accepted": len(source_rows), "rejected": 0},
            }, indent=2) + "\n", encoding="utf-8", newline="\n")
            page_titles = [
                "Executive Overview", "Volume & Backlog", "Priority & Severity", "Region & Site",
                "Product & Root Cause", "SLA & Lifecycle", "Risk & Critical",
                "Data Quality & V1-to-V2 Comparison",
            ]
            (v2 / "dashboard" / "dashboard_manifest.json").write_text(json.dumps({
                "schema_version": "1.0.0",
                "power_bi_artifact_claim": False,
                "pages": [{"title": title, "visuals": [{"title": "Test inventory evidence"}]} for title in page_titles],
            }, indent=2) + "\n", encoding="utf-8", newline="\n")

            output = run_comparison(v1, v2, root / "comparisons")
            manifest = json.loads((output / "comparison_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "PASS")
            self.assertEqual(manifest["artifact_type"], "machine-generated-current-evidence")
            self.assertEqual(manifest["v1_run_id"], json.loads((v1 / "manifest.json").read_text(encoding="utf-8"))["v1_run_id"])
            self.assertEqual(manifest["v2_run_id"], "v2-test")
            self.assertEqual(list(manifest["parity_rules"]), [f"PAR-{index:03d}" for index in range(1, 11)])
            self.assertFalse(manifest["conditional_extensions_in_retained_parity"])
            self.assertTrue((output / "results" / "kpi_parity.csv").is_file())
            self.assertTrue((output / "results" / "par_008_affected_ids.csv").is_file())
            self.assertTrue((output / "results" / "parity_rule_summary.json").is_file())
            self.assertTrue((output / "comparison_summary.md").is_file())
            self.assertTrue((output / "SHA256SUMS").is_file())
            with self.assertRaises(ComparisonError):
                run_comparison(v1, v2, root / "comparisons")


if __name__ == "__main__":
    unittest.main(verbosity=2)
