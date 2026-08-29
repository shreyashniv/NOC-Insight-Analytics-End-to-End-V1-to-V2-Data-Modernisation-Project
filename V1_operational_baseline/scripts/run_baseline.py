"""Verify or reproduce the immutable declared/reconstructed V1 baseline."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from baseline_core import DEFAULT_SOURCE, REPO_ROOT, run_baseline, validate_and_project, verify_frozen_identity


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--artifacts-root", type=Path, default=REPO_ROOT / "artifacts" / "runs" / "v1")
    parser.add_argument("--verify-only", action="store_true", help="Validate frozen identity and execute in a disposable directory.")
    args = parser.parse_args()
    source = args.source.resolve()
    verify_frozen_identity(source)
    rows = validate_and_project(source)
    if args.verify_only:
        with tempfile.TemporaryDirectory(prefix="noc-v1-verify-") as temporary:
            run_baseline(source, Path(temporary))
        print(f"PASS: frozen V1 identity, {len(rows)} rows, SQL, and expected results verified")
        return 0
    run_dir = run_baseline(source, args.artifacts_root.resolve())
    print(f"PASS: V1 evidence written to {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

