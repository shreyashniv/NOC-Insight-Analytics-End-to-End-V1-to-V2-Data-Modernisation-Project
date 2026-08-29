"""Fail-closed tests for the comparison-aware release dashboard wrapper."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_release_dashboard import build_release_dashboard


class ReleaseDashboardTests(unittest.TestCase):
    def test_release_manifest_binds_exact_comparison_manifest_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            v2_run = root / "v2"
            comparison = root / "comparison"
            output = root / "release-dashboard"
            (v2_run / "data").mkdir(parents=True)
            comparison.mkdir()
            (v2_run / "data" / "curated_tickets.csv").write_text(
                "ticket_id,v2_run_id\nT-001,v2-test\n",
                encoding="utf-8",
            )
            (v2_run / "run_manifest.json").write_text(
                json.dumps({"v2_run_id": "v2-test", "overall_status": "PASS"}),
                encoding="utf-8",
            )
            comparison_path = comparison / "comparison_manifest.json"
            comparison_path.write_text(
                json.dumps(
                    {
                        "comparison_id": "cmp-test",
                        "v2_run_id": "v2-test",
                        "status": "PASS",
                        "result_counts": {"PASS": 10},
                    },
                    indent=4,
                ) + "\n",
                encoding="utf-8",
            )
            build_release_dashboard(v2_run, comparison, output)
            manifest = json.loads((output / "dashboard_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["comparison"]["comparison_run_id"], "cmp-test")
            self.assertEqual(manifest["comparison"]["overall_status"], "PASS")
            self.assertEqual(
                manifest["comparison"]["supplied_input_sha256"],
                hashlib.sha256(comparison_path.read_bytes()).hexdigest(),
            )

    def test_existing_screenshots_block_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            v2_run = root / "v2"
            comparison = root / "comparison"
            output = root / "release-dashboard"
            (v2_run / "data").mkdir(parents=True)
            comparison.mkdir()
            (output / "screenshots").mkdir(parents=True)
            (output / "screenshots" / "stale.png").write_bytes(b"stale")
            (v2_run / "data" / "curated_tickets.csv").write_text("ticket_id\nT-001\n", encoding="utf-8")
            (v2_run / "run_manifest.json").write_text(
                json.dumps({"v2_run_id": "v2-test", "overall_status": "PASS"}),
                encoding="utf-8",
            )
            (comparison / "comparison_manifest.json").write_text(
                json.dumps({"v2_run_id": "v2-test", "status": "PASS"}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "screenshots already exist"):
                build_release_dashboard(v2_run, comparison, output)


if __name__ == "__main__":
    unittest.main()
