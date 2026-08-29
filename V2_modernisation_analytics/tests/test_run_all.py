"""Safety tests for the isolated one-command local demonstration."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import run_all


class RunAllIsolationTests(unittest.TestCase):
    def test_every_output_is_confined_to_unique_local_execution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"
            source.parent.mkdir(parents=True)
            source.write_text("ticket_id\nT-001\n", encoding="utf-8")
            calls: dict[str, Path] = {}

            def fake_v1(_: Path, output_root: Path) -> Path:
                calls["v1"] = output_root
                result = output_root / "v1-test"
                result.mkdir()
                return result

            def fake_v2(**kwargs: object) -> dict[str, object]:
                output_root = Path(str(kwargs["output_root"]))
                calls["v2"] = output_root
                result = output_root / str(kwargs["run_id"])
                result.mkdir()
                return {"overall_status": "PASS", "run_directory": str(result)}

            def fake_comparison(v1_dir: Path, v2_dir: Path, output_root: Path, *_: object) -> Path:
                calls["comparison"] = output_root
                self.assertTrue(v1_dir.is_relative_to(output_root.parent))
                self.assertTrue(v2_dir.is_relative_to(output_root.parent))
                result = output_root / "cmp-test"
                result.mkdir()
                (result / "comparison_manifest.json").write_text(
                    json.dumps({"status": "PASS"}),
                    encoding="utf-8",
                )
                return result

            def fake_dashboard(_: Path, __: Path, output_dir: Path) -> dict[str, object]:
                calls["dashboard"] = output_dir
                return {"overall_status": "PASS"}

            with (
                mock.patch.object(run_all, "verify_frozen_identity"),
                mock.patch.object(run_all, "run_baseline", side_effect=fake_v1),
                mock.patch.object(run_all, "run_pipeline", side_effect=fake_v2),
                mock.patch.object(run_all, "run_comparison", side_effect=fake_comparison),
                mock.patch.object(run_all, "build_release_dashboard", side_effect=fake_dashboard),
            ):
                summary = run_all.execute_local_demo(
                    repo_root=root,
                    execution_id="exec-test-001",
                )

            execution_root = root / "artifacts" / "local-executions" / "exec-test-001"
            self.assertEqual(calls, {
                "v1": execution_root / "v1",
                "v2": execution_root / "v2",
                "comparison": execution_root / "comparison",
                "dashboard": execution_root / "dashboard",
            })
            self.assertEqual(summary["execution_id"], "exec-test-001")
            self.assertEqual(summary["execution_directory"], "artifacts\\local-executions\\exec-test-001")
            self.assertTrue(all(Path(str(summary[key])).is_relative_to(Path("artifacts/local-executions/exec-test-001")) for key in (
                "v1_run_directory", "v2_run_directory", "comparison_directory", "comparison_aware_dashboard",
            )))
            self.assertFalse((root / "artifacts" / "runs").exists())
            self.assertFalse((root / "artifacts" / "comparisons").exists())
            self.assertFalse((root / "artifacts" / "release").exists())

    def test_existing_or_invalid_execution_id_fails_before_any_layer_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"
            source.parent.mkdir(parents=True)
            source.write_text("ticket_id\nT-001\n", encoding="utf-8")
            existing = root / "artifacts" / "local-executions" / "exec-existing"
            existing.mkdir(parents=True)
            sentinel = existing / "keep.txt"
            sentinel.write_text("do not replace", encoding="utf-8")
            with (
                mock.patch.object(run_all, "verify_frozen_identity"),
                mock.patch.object(run_all, "run_baseline") as baseline,
            ):
                with self.assertRaises(FileExistsError):
                    run_all.execute_local_demo(repo_root=root, execution_id="exec-existing")
                with self.assertRaises(ValueError):
                    run_all.execute_local_demo(repo_root=root, execution_id="../escape")
            baseline.assert_not_called()
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "do not replace")

    def test_main_prints_all_isolated_paths(self) -> None:
        summary = {
            "overall_status": "PASS",
            "execution_id": "exec-test",
            "execution_directory": "artifacts/local-executions/exec-test",
            "v1_run_directory": "artifacts/local-executions/exec-test/v1/v1-test",
            "v2_run_directory": "artifacts/local-executions/exec-test/v2/v2-test",
            "comparison_directory": "artifacts/local-executions/exec-test/comparison/cmp-test",
            "comparison_aware_dashboard": "artifacts/local-executions/exec-test/dashboard",
        }
        stream = io.StringIO()
        with mock.patch.object(run_all, "execute_local_demo", return_value=summary), redirect_stdout(stream):
            self.assertEqual(run_all.main(), 0)
        self.assertEqual(json.loads(stream.getvalue()), summary)


if __name__ == "__main__":
    unittest.main()
