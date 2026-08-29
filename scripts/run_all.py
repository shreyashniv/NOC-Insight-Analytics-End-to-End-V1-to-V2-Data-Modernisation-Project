"""Execute V1, V2 and the independent comparison on one immutable cohort."""

from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
import re
import sys
from uuid import uuid4


REPO_ROOT = Path(__file__).resolve().parents[1]
ENTRYPOINT_SCRIPTS = Path(__file__).resolve().parent
V1_SCRIPTS = REPO_ROOT / "V1_operational_baseline" / "scripts"
V2_SOURCE = REPO_ROOT / "V2_modernisation_analytics" / "src"
COMPARISON_SCRIPTS = REPO_ROOT / "comparison" / "scripts"
for path in (ENTRYPOINT_SCRIPTS, V1_SCRIPTS, V2_SOURCE, COMPARISON_SCRIPTS):
    sys.path.insert(0, str(path))

from baseline_core import run_baseline, verify_frozen_identity  # noqa: E402
from build_release_dashboard import build_release_dashboard  # noqa: E402
from comparison_engine import DEFAULT_APPROVALS, DEFAULT_CONFIG, DEFAULT_MAPPING_DIR, run_comparison  # noqa: E402
from noc_insight.etl.pipeline import run_pipeline  # noqa: E402


EXECUTION_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,63}$")


def new_execution_id() -> str:
    """Return a filesystem-safe, globally unique local execution identity."""

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return f"exec-{timestamp}-{uuid4().hex[:8]}"


def execute_local_demo(*, repo_root: Path = REPO_ROOT, execution_id: str | None = None) -> dict[str, object]:
    """Run every layer under one new local-only execution subtree."""

    repo_root = repo_root.resolve()
    selected_execution_id = execution_id or new_execution_id()
    if not EXECUTION_ID_PATTERN.fullmatch(selected_execution_id):
        raise ValueError("execution_id must contain only letters, numbers, dot, underscore or hyphen")

    source = repo_root / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"
    verify_frozen_identity(source)

    execution_root = repo_root / "artifacts" / "local-executions" / selected_execution_id
    execution_root.mkdir(parents=True, exist_ok=False)
    v1_root = execution_root / "v1"
    v2_root = execution_root / "v2"
    comparison_root = execution_root / "comparison"
    presentation_dashboard = execution_root / "dashboard"
    for directory in (v1_root, v2_root, comparison_root, presentation_dashboard):
        directory.mkdir()

    v1_dir = run_baseline(source, v1_root)
    v2_run_id = f"v2-{selected_execution_id}"
    v2 = run_pipeline(
        settings_path=repo_root / "V2_modernisation_analytics" / "config" / "settings.toml",
        input_path=source,
        output_root=v2_root,
        run_id=v2_run_id,
    )
    v2_dir = Path(v2["run_directory"])
    comparison_dir = run_comparison(
        v1_dir, v2_dir, comparison_root,
        DEFAULT_CONFIG, DEFAULT_APPROVALS, DEFAULT_MAPPING_DIR, None, None,
    )
    comparison_manifest = json.loads((comparison_dir / "comparison_manifest.json").read_text(encoding="utf-8"))
    build_release_dashboard(v2_dir, comparison_dir, presentation_dashboard)
    summary = {
        "overall_status": "PASS" if v2["overall_status"] == "PASS" and comparison_manifest["status"] == "PASS" else "FAIL",
        "execution_id": selected_execution_id,
        "execution_directory": str(execution_root.relative_to(repo_root)),
        "source": str(source.relative_to(repo_root)),
        "v1_run_directory": str(v1_dir.relative_to(repo_root)),
        "v2_run_directory": str(v2_dir.relative_to(repo_root)),
        "comparison_directory": str(comparison_dir.relative_to(repo_root)),
        "comparison_aware_dashboard": str(presentation_dashboard.relative_to(repo_root)),
        "synthetic_data_only": True,
    }
    return summary


def main() -> int:
    summary = execute_local_demo()
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
