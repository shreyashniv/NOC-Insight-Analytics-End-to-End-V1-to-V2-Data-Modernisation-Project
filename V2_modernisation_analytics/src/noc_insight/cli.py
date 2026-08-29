"""Command-line entry points for the portable NOC Insight reference project."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import sys
from typing import Sequence

from .config import load_json_yaml, load_settings
from .etl.pipeline import run_pipeline


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="noc-insight", description="Reproducible synthetic NOC analytics reference pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)
    pipeline = subparsers.add_parser("pipeline", help="Run ETL, DQ, warehouse and dashboard publication")
    pipeline.add_argument("--config", required=True, type=Path)
    pipeline.add_argument("--input", required=True, type=Path)
    pipeline.add_argument("--output-dir", required=True, type=Path)
    pipeline.add_argument("--run-id")
    pipeline.add_argument("--comparison-summary", type=Path)
    validate = subparsers.add_parser("validate-config", help="Validate settings, contract and DQ catalogue without processing data")
    validate.add_argument("--config", required=True, type=Path)
    dashboard = subparsers.add_parser("dashboard", help="Build the standalone HTML dashboard from a curated CSV")
    dashboard.add_argument("--input", required=True, type=Path)
    dashboard.add_argument("--output-dir", required=True, type=Path)
    dashboard.add_argument("--run-manifest", type=Path)
    dashboard.add_argument("--comparison-summary", type=Path)
    serve = subparsers.add_parser("serve", help="Serve an existing dashboard locally without modifying its evidence")
    serve.add_argument("--dashboard-dir", required=True, type=Path)
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    return parser


def _read_json(path: Path | None) -> dict | None:
    return None if path is None else json.loads(path.read_text(encoding="utf-8"))


def _serve(directory: Path, host: str, port: int) -> int:
    if not (directory / "index.html").is_file():
        raise FileNotFoundError(f"Dashboard index is missing: {directory / 'index.html'}")
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory.resolve()))
    server = ThreadingHTTPServer((host, port), handler)
    print(f"Serving the local reference dashboard at http://{host}:{port}/index.html")
    print("This serves already generated static files read-only; it is not a production real-time service.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "pipeline":
        result = run_pipeline(settings_path=args.config, input_path=args.input, output_root=args.output_dir, run_id=args.run_id, comparison_summary=args.comparison_summary)
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return 0
    if args.command == "validate-config":
        settings = load_settings(args.config)
        contract = load_json_yaml(settings.contract_file)
        rules = load_json_yaml(settings.rules_file)
        print(json.dumps({"overall_status": "PASS", "settings": str(settings.source_path), "contract_id": contract.get("contract_id"), "contract_version": contract.get("version"), "source_contract_id": contract.get("source_contract_id"), "source_contract_version": contract.get("source_contract_version"), "curated_output_field_count": len(contract.get("output_fields", [])), "ruleset_id": rules.get("ruleset_id"), "rule_count": len(rules.get("rules", []))}, indent=2, sort_keys=True))
        return 0
    if args.command == "dashboard":
        from .dashboard import build_dashboard
        result = build_dashboard(args.input, args.output_dir, run_manifest=_read_json(args.run_manifest), comparison_summary=_read_json(args.comparison_summary))
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return 0
    if args.command == "serve":
        return _serve(args.dashboard_dir, args.host, args.port)
    return 2


if __name__ == "__main__":
    sys.exit(main())
