"""Human-friendly entry point for the declared/reconstructed V1 baseline."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    command = [sys.executable, str(REPO_ROOT / "V1_operational_baseline" / "scripts" / "run_baseline.py"), *sys.argv[1:]]
    return subprocess.run(command, cwd=REPO_ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
