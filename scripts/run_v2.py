"""Run V2 with professional defaults while retaining all CLI overrides."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "V2_modernisation_analytics" / "src"))

from noc_insight.cli import main as v2_main  # noqa: E402


def main() -> int:
    if len(sys.argv) > 1:
        return v2_main(sys.argv[1:])
    run_id = datetime.now(UTC).strftime("v2-%Y%m%dT%H%M%SZ")
    return v2_main([
        "pipeline", "--config", str(REPO_ROOT / "V2_modernisation_analytics" / "config" / "settings.toml"),
        "--input", str(REPO_ROOT / "shared" / "data" / "sample" / "canonical_ticket_snapshot.csv"),
        "--output-dir", str(REPO_ROOT / "artifacts" / "runs" / "v2"), "--run-id", run_id,
    ])


if __name__ == "__main__":
    raise SystemExit(main())
