"""Focused shared-schema and ticket-row reconciliation utility."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from comparison_engine import DEFAULT_APPROVALS, DEFAULT_CONFIG, compare_rows, load_csv, load_json, parse_approvals, write_csv


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v1-rows", type=Path, required=True)
    parser.add_argument("--v2-rows", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--approved-differences", type=Path, default=DEFAULT_APPROVALS)
    args = parser.parse_args()
    config = load_json(args.config)
    _, approvals = parse_approvals(args.approved_differences)
    v1_fields, v1_rows = load_csv(args.v1_rows)
    v2_fields, v2_rows = load_csv(args.v2_rows)
    schema, rows = compare_rows(v1_fields, v1_rows, v2_fields, v2_rows, config, approvals)
    write_csv(args.output_dir / "schema_reconciliation.csv", ["rule_id", "field", "expected_kind", "v1_present", "v2_present", "status", "approval_id"], schema)
    write_csv(args.output_dir / "row_reconciliation.csv", ["rule_id", "ticket_id", "field", "v1_value", "v2_value", "difference", "status", "approval_id"], rows)
    failures = sum(item["status"] == "FAIL" for item in [*schema, *rows])
    print(json.dumps({"status": "PASS" if failures == 0 else "FAIL", "failures": failures}))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

