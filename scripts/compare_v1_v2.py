"""Human-friendly entry point for the independent V1-to-V2 comparison."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    command = [sys.executable, str(REPO_ROOT / "comparison" / "scripts" / "run_comparison.py"), *sys.argv[1:]]
    return subprocess.run(command, cwd=REPO_ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
