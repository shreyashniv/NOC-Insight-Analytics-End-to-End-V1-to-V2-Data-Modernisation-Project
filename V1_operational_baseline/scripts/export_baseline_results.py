"""Export deterministic V1 SQL results from an existing SQLite database."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from baseline_core import export_results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    database = args.database.resolve()
    if not database.is_file():
        parser.error(f"Database not found: {database.name}")
    connection = sqlite3.connect(f"file:{database.as_posix()}?mode=ro", uri=True)
    try:
        paths = export_results(connection, args.output_dir.resolve())
    finally:
        connection.close()
    print("Exported " + ", ".join(path.name for path in paths.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

