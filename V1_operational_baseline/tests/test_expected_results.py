"""Identity and end-to-end evidence tests for the declared V1 baseline."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path


V1_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V1_DIR / "scripts"))
from baseline_core import DEFAULT_SOURCE, run_baseline, validate_and_project, verify_frozen_identity  # noqa: E402


class ExpectedResultTests(unittest.TestCase):
    def test_projection_matches_reviewed_rows(self) -> None:
        generated = validate_and_project(DEFAULT_SOURCE)
        expected_path = V1_DIR / "expected_results" / "tickets_projection.csv"
        with expected_path.open(newline="", encoding="utf-8") as handle:
            expected = list(csv.DictReader(handle))
        self.assertEqual(generated, expected)

    def test_frozen_identity_and_full_run(self) -> None:
        manifest = verify_frozen_identity(DEFAULT_SOURCE)
        self.assertEqual(manifest["baseline_status"], "DECLARED_RECONSTRUCTED")
        with tempfile.TemporaryDirectory(prefix="noc-v1-e2e-") as temporary:
            run_dir = run_baseline(DEFAULT_SOURCE, Path(temporary))
            run_manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(run_manifest["status"], "PASS")
            self.assertEqual(run_manifest["source"]["row_count"], 32)
            self.assertTrue((run_dir / "SHA256SUMS").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)

