"""Create immutable independent V1-to-V2 comparison evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from comparison_engine import DEFAULT_APPROVALS, DEFAULT_CONFIG, DEFAULT_MAPPING_DIR, REPO_ROOT, run_comparison


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v1-run-dir", type=Path, required=True)
    parser.add_argument("--v2-run-dir", type=Path, required=True)
    parser.add_argument("--v1-rows", type=Path)
    parser.add_argument("--v2-rows", type=Path)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--approved-differences", type=Path, default=DEFAULT_APPROVALS)
    parser.add_argument("--mapping-dir", type=Path, default=DEFAULT_MAPPING_DIR)
    parser.add_argument("--output-root", type=Path, default=REPO_ROOT / "artifacts" / "comparisons")
    args = parser.parse_args()
    output = run_comparison(
        args.v1_run_dir.resolve(), args.v2_run_dir.resolve(), args.output_root.resolve(),
        args.config.resolve(), args.approved_differences.resolve(), args.mapping_dir.resolve(),
        args.v1_rows.resolve() if args.v1_rows else None,
        args.v2_rows.resolve() if args.v2_rows else None,
    )
    manifest = json.loads((output / "comparison_manifest.json").read_text(encoding="utf-8"))
    print(f"{manifest['status']}: comparison evidence written to {output}")
    return 0 if manifest["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

