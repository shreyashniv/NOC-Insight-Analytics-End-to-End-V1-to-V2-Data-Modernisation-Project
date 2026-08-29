"""Load the six-field V1 projection into a new SQLite database."""

from __future__ import annotations

import argparse
from pathlib import Path

from baseline_core import connect_and_load, validate_and_project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    args = parser.parse_args()
    rows = validate_and_project(args.source.resolve())
    connection = connect_and_load(args.database.resolve(), rows)
    connection.close()
    print(f"Loaded {len(rows)} ticket rows into {args.database.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

