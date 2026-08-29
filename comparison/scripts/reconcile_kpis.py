"""Focused independent retained-KPI reconciliation utility."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from comparison_engine import DEFAULT_APPROVALS, DEFAULT_CONFIG, compare_kpis, load_csv, load_json, parse_approvals, write_csv


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v1-rows", type=Path, required=True)
    parser.add_argument("--v2-rows", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--approved-differences", type=Path, default=DEFAULT_APPROVALS)
    args = parser.parse_args()
    config = load_json(args.config)
    _, approvals = parse_approvals(args.approved_differences)
    _, v1_rows = load_csv(args.v1_rows)
    _, v2_rows = load_csv(args.v2_rows)
    results = compare_kpis(v1_rows, v2_rows, config, approvals)
    fields = ["rule_id", "kpi_id", "dimensions", "dimension_value", "v1_value", "v2_value", "difference", "tolerance", "status", "approval_id"]
    write_csv(args.output, fields, results)
    failures = sum(item["status"] == "FAIL" for item in results)
    print(json.dumps({"status": "PASS" if failures == 0 else "FAIL", "failures": failures}))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

