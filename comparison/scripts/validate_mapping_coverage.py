"""Focused V1-to-V2 mapping-document coverage validator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from comparison_engine import DEFAULT_APPROVALS, DEFAULT_CONFIG, DEFAULT_MAPPING_DIR, compare_mappings, load_json, parse_approvals, write_csv


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping-dir", type=Path, default=DEFAULT_MAPPING_DIR)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--approved-differences", type=Path, default=DEFAULT_APPROVALS)
    args = parser.parse_args()
    config = load_json(args.config)
    _, approvals = parse_approvals(args.approved_differences)
    results = compare_mappings(args.mapping_dir, config, approvals)
    fields = ["rule_id", "mapping_file", "exists", "row_count", "minimum_rows", "has_v1_column", "has_v2_column", "has_status_column", "sha256", "status", "approval_id"]
    write_csv(args.output, fields, results)
    failures = sum(item["status"] == "FAIL" for item in results)
    print(json.dumps({"status": "PASS" if failures == 0 else "FAIL", "failures": failures}))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

