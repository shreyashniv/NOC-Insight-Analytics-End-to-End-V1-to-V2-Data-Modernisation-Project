"""Build a comparison-aware presentation dashboard without mutating run evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
V2_SOURCE = REPO_ROOT / "V2_modernisation_analytics" / "src"
sys.path.insert(0, str(V2_SOURCE))

from noc_insight.dashboard import build_dashboard  # noqa: E402


def build_release_dashboard(v2_run_dir: Path, comparison_dir: Path, output_dir: Path) -> dict:
    v2_run_dir = v2_run_dir.resolve()
    comparison_dir = comparison_dir.resolve()
    output_dir = output_dir.resolve()
    if output_dir == v2_run_dir or v2_run_dir in output_dir.parents:
        raise ValueError("Release dashboard output must be outside immutable V2 run evidence")
    screenshots_dir = output_dir / "screenshots"
    if screenshots_dir.is_dir() and any(screenshots_dir.iterdir()):
        raise ValueError(
            "Release dashboard screenshots already exist; remove or archive them and recapture "
            "after the dashboard is rebuilt so evidence identities cannot become stale"
        )

    run_manifest_path = v2_run_dir / "run_manifest.json"
    comparison_manifest_path = comparison_dir / "comparison_manifest.json"
    curated_path = v2_run_dir / "data" / "curated_tickets.csv"
    for required in (run_manifest_path, comparison_manifest_path, curated_path):
        if not required.is_file():
            raise FileNotFoundError(f"Required evidence is missing: {required}")

    run_manifest = json.loads(run_manifest_path.read_text(encoding="utf-8"))
    comparison_manifest = json.loads(comparison_manifest_path.read_text(encoding="utf-8"))
    run_id = str(run_manifest.get("v2_run_id") or run_manifest.get("run_id") or "")
    if comparison_manifest.get("v2_run_id") != run_id:
        raise ValueError("Comparison evidence does not bind the selected V2 run")
    if run_manifest.get("overall_status") != "PASS" or comparison_manifest.get("status") != "PASS":
        raise ValueError("Release dashboard requires passing V2 and comparison evidence")

    return build_dashboard(
        curated_path,
        output_dir,
        run_manifest=run_manifest,
        comparison_summary=comparison_manifest_path,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v2-run-dir", required=True, type=Path)
    parser.add_argument("--comparison-dir", required=True, type=Path)
    parser.add_argument("--output-dir", default=REPO_ROOT / "artifacts" / "release" / "dashboard", type=Path)
    args = parser.parse_args()
    result = build_release_dashboard(args.v2_run_dir, args.comparison_dir, args.output_dir)
    print(json.dumps({"overall_status": "PASS", "run_id": result["run_id"], "output_dir": str(args.output_dir), "page_count": result["page_count"], "visual_count": result["visual_count"]}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
