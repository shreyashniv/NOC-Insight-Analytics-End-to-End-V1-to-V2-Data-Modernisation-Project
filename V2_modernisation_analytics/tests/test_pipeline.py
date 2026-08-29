"""End-to-end publication tests for successful and failed V2 runs."""

from __future__ import annotations

import csv
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from noc_insight.etl.pipeline import PipelineValidationError, run_pipeline

from support import SETTINGS_PATH, raw_row, unresolved_raw_row, write_source_csv


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _verify_sha256sums(root: Path) -> None:
    checksum = root / "SHA256SUMS"
    assert checksum.is_file()
    seen: set[str] = set()
    for line in checksum.read_text(encoding="utf-8").splitlines():
        digest, relative = line.split("  ", 1)
        target = root / relative
        assert target.is_file(), relative
        assert _hash(target) == digest, relative
        seen.add(relative)
    expected = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*") if path.is_file() and path.name != "SHA256SUMS"
    }
    assert seen == expected


class PipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.output_root = self.root / "runs"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_full_success_publishes_atomic_traceable_run(self) -> None:
        source = write_source_csv(self.root / "source.csv", [
            raw_row("NOC-910001"),
            unresolved_raw_row("NOC-910002", region="South", site="STH-01", priority="P3"),
            raw_row("NOC-910003", region="West", site="WST-01", product_area="Cloud", owning_team="Cloud Ops", status="Closed"),
        ])
        result = run_pipeline(
            settings_path=SETTINGS_PATH,
            input_path=source,
            output_root=self.output_root,
            run_id="v2-integration-pass",
        )
        run_dir = self.output_root / "v2-integration-pass"
        self.assertEqual(result["overall_status"], "PASS")
        self.assertEqual(Path(result["run_directory"]), run_dir)
        self.assertTrue(run_dir.is_dir())
        self.assertFalse((self.output_root / ".v2-integration-pass.tmp").exists())
        self.assertFalse((self.output_root / "v2-integration-pass-failed").exists())

        manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
        compatibility = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
        dq = json.loads((run_dir / "evidence" / "dq_summary.json").read_text(encoding="utf-8"))
        dashboard = json.loads((run_dir / "dashboard" / "dashboard_manifest.json").read_text(encoding="utf-8"))
        events = [json.loads(line) for line in (run_dir / "evidence" / "etl_events.jsonl").read_text(encoding="utf-8").splitlines()]
        warehouse = json.loads((run_dir / "evidence" / "warehouse_validation.json").read_text(encoding="utf-8"))
        release = json.loads((run_dir / "release_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest, compatibility)
        self.assertEqual(manifest["rows"], {"source": 3, "accepted": 3, "rejected": 0})
        self.assertEqual(manifest["source"]["sha256"], _hash(source))
        self.assertEqual(dq["overall_status"], "PASS")
        self.assertEqual(dq["rule_count"], 17)
        self.assertEqual(warehouse["overall_status"], "PASS")
        self.assertEqual(warehouse["fact_rows"], 3)
        self.assertEqual(dashboard["page_count"], 8)
        self.assertEqual(dashboard["visual_count"], 24)
        final_dq_events = [event for event in events if event["event_name"] == "data_quality_completed"]
        self.assertEqual(len(final_dq_events), 1)
        self.assertEqual(final_dq_events[0]["rule_count"], 17)
        dashboard_events = [event for event in events if event["event_name"] == "dashboard_built"]
        self.assertEqual(dashboard_events[0]["visual_count"], 24)
        self.assertFalse(dashboard["production_realtime_claim"])
        self.assertFalse(dashboard["power_bi_artifact_claim"])
        self.assertGreater(release["file_count"], 10)

        curated = run_dir / "data" / "curated_tickets.csv"
        with curated.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3)
        self.assertEqual({row["v2_run_id"] for row in rows}, {"v2-integration-pass"})
        database = run_dir / "warehouse" / "noc_insight_warehouse.sqlite"
        with closing(sqlite3.connect(database)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM fact_ticket").fetchone()[0], 3)
            self.assertEqual(connection.execute("SELECT total_tickets FROM vw_kpi_summary").fetchone()[0], 3)
        _verify_sha256sums(run_dir)

    def test_duplicate_key_failure_withholds_success_outputs(self) -> None:
        source = write_source_csv(self.root / "duplicates.csv", [
            raw_row("NOC-920001"), raw_row("NOC-920001"),
        ])
        with self.assertRaises(PipelineValidationError):
            run_pipeline(
                settings_path=SETTINGS_PATH,
                input_path=source,
                output_root=self.output_root,
                run_id="v2-integration-fail",
            )
        failed = self.output_root / "v2-integration-fail-failed"
        self.assertTrue(failed.is_dir())
        self.assertFalse((self.output_root / "v2-integration-fail").exists())
        self.assertFalse((self.output_root / ".v2-integration-fail.tmp").exists())
        self.assertFalse((failed / "data" / "curated_tickets.csv").exists())
        self.assertFalse((failed / "warehouse").exists())
        self.assertFalse((failed / "run_manifest.json").exists())
        self.assertFalse((failed / "manifest.json").exists())
        failure = json.loads((failed / "failure_manifest.json").read_text(encoding="utf-8"))
        dq = json.loads((failed / "evidence" / "dq_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(failure["overall_status"], "FAIL")
        self.assertTrue(failure["publication_withheld"])
        self.assertEqual(dq["overall_status"], "FAIL")
        self.assertGreater(dq["blocker_count"], 0)
        _verify_sha256sums(failed)


if __name__ == "__main__":
    unittest.main()
