#!/usr/bin/env python3
"""Generate portable release manifests, screenshot provenance, SBOM and hashes."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
import mimetypes
import os
from pathlib import Path
import sys
from typing import Any, Iterable, Sequence
from uuid import NAMESPACE_URL, uuid5


RELEASE_ROOT = Path("artifacts/release")
VERIFICATION_SUMMARY = RELEASE_ROOT / "verification/verification_summary.json"
SCREENSHOT_MANIFEST = RELEASE_ROOT / "screenshot_manifest.json"
REPOSITORY_MANIFEST_CSV = RELEASE_ROOT / "repository_manifest.csv"
REPOSITORY_MANIFEST_JSON = RELEASE_ROOT / "repository_manifest.json"
SBOM_PATH = RELEASE_ROOT / "SBOM.cdx.json"
RELEASE_SUMMARY = RELEASE_ROOT / "release_summary.json"
RELEASE_CHECKSUMS = RELEASE_ROOT / "SHA256SUMS"
HTML_VISUAL_MANIFEST = Path(
    "V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv"
)
DIAGRAM_RENDER_MANIFEST = Path("docs/diagrams/render_manifest.csv")
LOG_INDEX = Path("logs/LOG_INDEX.csv")
MANIFEST_EXCLUSIONS = {
    REPOSITORY_MANIFEST_CSV.as_posix(),
    REPOSITORY_MANIFEST_JSON.as_posix(),
    RELEASE_CHECKSUMS.as_posix(),
}
IGNORED_PARTS = {
    ".git", ".idea", ".pytest_cache", ".ruff_cache", ".venv", "node_modules",
    "__pycache__", ".spreadsheet_work",
}
IGNORED_SUFFIXES = {".pyc", ".pyo", ".tmp", ".swp", ".zip"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def format_timestamp(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(value, encoding="utf-8", newline="\n")
    os.replace(temporary, path)


def atomic_json(path: Path, value: Any) -> None:
    atomic_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sole_directory(path: Path, label: str) -> Path:
    values = sorted(item for item in path.iterdir() if item.is_dir())
    if len(values) != 1:
        raise ValueError(f"Expected exactly one {label} evidence directory, observed {len(values)}")
    return values[0]


def repository_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in IGNORED_PARTS for part in relative.parts):
            continue
        if path.suffix.lower() in IGNORED_SUFFIXES:
            continue
        if relative.as_posix() in MANIFEST_EXCLUSIONS:
            continue
        yield path


def media_type(path: Path) -> str:
    explicit = {
        ".dax": "text/plain",
        ".m": "text/plain",
        ".md": "text/markdown",
        ".sqlite": "application/vnd.sqlite3",
        ".sqlite3": "application/vnd.sqlite3",
        ".toml": "application/toml",
        ".yaml": "application/yaml",
        ".yml": "application/yaml",
    }
    return explicit.get(path.suffix.lower(), mimetypes.guess_type(path.name)[0] or "application/octet-stream")


def category(relative: str) -> str:
    parts = Path(relative).parts
    suffix = Path(relative).suffix.lower()
    if relative.startswith("artifacts/release/"):
        return "release_evidence"
    if relative.startswith("artifacts/runs/") or relative.startswith("artifacts/comparisons/"):
        return "immutable_runtime_evidence"
    if relative.startswith(".github/workflows/"):
        return "continuous_integration"
    if "tests" in parts:
        return "test"
    if suffix in {".md", ".png"} and (relative.startswith("docs/") or len(parts) == 1):
        return "documentation"
    if suffix in {".csv", ".sqlite", ".sqlite3"}:
        return "data"
    if suffix in {".py", ".sql", ".dax", ".m", ".js", ".mjs", ".html", ".css"}:
        return "source"
    if suffix in {".json", ".toml", ".yaml", ".yml", ".ini", ".cfg"}:
        return "configuration"
    return "other"


def build_screenshot_manifest(root: Path, v2_dir: Path, comparison_dir: Path) -> dict[str, Any]:
    dashboard = root / RELEASE_ROOT / "dashboard"
    dashboard_manifest_path = dashboard / "dashboard_manifest.json"
    dashboard_data_path = dashboard / "dashboard_data.json"
    html_path = dashboard / "index.html"
    for required in (dashboard_manifest_path, dashboard_data_path, html_path):
        if not required.is_file():
            raise FileNotFoundError(f"Required dashboard artifact is missing: {required}")
    dashboard_manifest = load_json(dashboard_manifest_path)
    dashboard_data = load_json(dashboard_data_path)
    if dashboard_manifest.get("run_id") != v2_dir.name:
        raise ValueError("Dashboard manifest is not bound to the sole V2 evidence run")
    if dashboard_data.get("identity", {}).get("run_id") != v2_dir.name:
        raise ValueError("Dashboard data is not bound to the sole V2 evidence run")
    if dashboard_data.get("comparison", {}).get("comparison_run_id") != comparison_dir.name:
        raise ValueError("Dashboard data is not bound to the sole comparison run")
    for label, path in (("data", dashboard_data_path), ("html", html_path)):
        declared = dashboard_manifest.get("artifacts", {}).get(label, {}).get("sha256")
        if declared != sha256_file(path):
            raise ValueError(f"Dashboard manifest hash does not match {path.name}")

    screenshots = sorted((dashboard / "screenshots").glob("*.png"))
    if not screenshots:
        raise ValueError("No dashboard screenshots were found")
    records = []
    for path in screenshots:
        stat = path.stat()
        records.append({
            "path": path.relative_to(root).as_posix(),
            "bytes": stat.st_size,
            "sha256": sha256_file(path),
            "captured_at_utc": format_timestamp(stat.st_mtime),
        })
    capture_batch = max(item["captured_at_utc"] for item in records)
    return {
        "schema_version": "1.0.0",
        "artifact_type": "machine-generated-screenshot-provenance",
        "status": "PASS",
        "generated_at_utc": utc_now(),
        "capture": {
            "tool": "Codex in-app Chromium browser screenshot",
            "mode": "visible rendered local static dashboard",
            "capture_batch_utc": capture_batch,
            "timestamp_source": "PNG filesystem modification time recorded at capture",
            "screenshot_count": len(records),
        },
        "evidence_binding": {
            "v2_run_id": v2_dir.name,
            "comparison_id": comparison_dir.name,
            "dashboard_generated_at_utc": dashboard_manifest.get("generated_at_utc"),
            "dashboard_manifest_path": dashboard_manifest_path.relative_to(root).as_posix(),
            "dashboard_manifest_sha256": sha256_file(dashboard_manifest_path),
            "dashboard_data_sha256": sha256_file(dashboard_data_path),
            "dashboard_html_sha256": sha256_file(html_path),
        },
        "screenshots": records,
        "truth_statement": (
            "Screenshots show the local static reference dashboard generated from the bundled "
            "deterministic synthetic fixture; they are not evidence of a production real-time service."
        ),
    }


def build_sbom(root: Path, v2_dir: Path) -> dict[str, Any]:
    project = load_json(v2_dir / "run_manifest.json").get("project", {})
    version = str(project.get("version", "2.0.0"))
    component_ref = f"pkg:pypi/noc-insight-analytics@{version}"
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid5(NAMESPACE_URL, component_ref + ':' + v2_dir.name)}",
        "version": 1,
        "metadata": {
            "timestamp": utc_now(),
            "tools": {
                "components": [{
                    "type": "application",
                    "name": "Python standard library release-evidence generator",
                    "version": sys.version.split()[0],
                }]
            },
            "component": {
                "type": "application",
                "bom-ref": component_ref,
                "group": "repository-reference-implementation",
                "name": "noc-insight-analytics",
                "version": version,
                "description": (
                    "Deterministic V1-to-V2 NOC analytics reference implementation using synthetic data."
                ),
                "licenses": [{"license": {"id": "MIT"}}],
                "purl": component_ref,
                "properties": [
                    {"name": "noc-insight:runtime", "value": "Python >=3.11 standard library"},
                    {"name": "noc-insight:third-party-runtime-dependency-count", "value": "0"},
                    {"name": "noc-insight:data-classification", "value": "SYNTHETIC_PUBLIC_TRAINING"},
                    {"name": "noc-insight:v2-run-id", "value": v2_dir.name},
                ],
            },
            "properties": [
                {
                    "name": "noc-insight:dependency-scope-note",
                    "value": (
                        "No third-party runtime dependencies are declared. setuptools is a build-system "
                        "requirement only and is not needed to execute the repository directly."
                    ),
                }
            ],
        },
        "components": [],
        "dependencies": [{"ref": component_ref, "dependsOn": []}],
    }


def build_release_summary(
    root: Path,
    v1_dir: Path,
    v2_dir: Path,
    comparison_dir: Path,
    verification: dict[str, Any],
) -> dict[str, Any]:
    v1_manifest = load_json(v1_dir / "manifest.json")
    v2_manifest = load_json(v2_dir / "run_manifest.json")
    comparison_manifest = load_json(comparison_dir / "comparison_manifest.json")
    dashboard_data = load_json(root / RELEASE_ROOT / "dashboard/dashboard_data.json")
    workbook = root / RELEASE_ROOT / "NOC_Insight_Analytical_Evidence_Workbook.xlsx"
    required = [
        root / SCREENSHOT_MANIFEST,
        root / SBOM_PATH,
        root / VERIFICATION_SUMMARY,
        root / HTML_VISUAL_MANIFEST,
        root / DIAGRAM_RENDER_MANIFEST,
        root / LOG_INDEX,
        workbook,
    ]
    for path in required:
        if not path.is_file():
            raise FileNotFoundError(f"Required release file is missing: {path}")
    release_statuses = {
        "verification": verification.get("overall_status"),
        "repository_integrity": verification.get("integrity", {}).get("status"),
        "v1": v1_manifest.get("status"),
        "v2": v2_manifest.get("overall_status"),
        "comparison": comparison_manifest.get("status"),
        "data_quality": v2_manifest.get("data_quality", {}).get("overall_status"),
    }
    overall = "PASS" if all(value == "PASS" for value in release_statuses.values()) else "FAIL"
    counts = comparison_manifest.get("result_counts", {})
    with (root / HTML_VISUAL_MANIFEST).open(encoding="utf-8-sig", newline="") as handle:
        html_preview_rows = list(csv.DictReader(handle))
    with (root / DIAGRAM_RENDER_MANIFEST).open(encoding="utf-8-sig", newline="") as handle:
        diagram_rows = list(csv.DictReader(handle))
    with (root / LOG_INDEX).open(encoding="utf-8-sig", newline="") as handle:
        log_index_rows = list(csv.DictReader(handle))
    return {
        "schema_version": "1.0.0",
        "artifact_type": "machine-generated-release-summary",
        "overall_status": overall,
        "generated_at_utc": utc_now(),
        "release_identity": {
            "name": "NOC Insight Analytics V1-to-V2 Professional Reference Repository",
            "version": "2.0.0",
            "audited_source_snapshot_commit": v1_manifest.get("audited_source_snapshot_commit"),
            "v1_run_id": v1_dir.name,
            "v2_run_id": v2_dir.name,
            "comparison_id": comparison_dir.name,
        },
        "status_gates": release_statuses,
        "verification": {
            "tests_passed": verification.get("test_totals", {}).get("observed"),
            "tests_expected": verification.get("test_totals", {}).get("expected"),
            "checks_passed": verification.get("checks_passed"),
            "checks_failed": verification.get("checks_failed"),
            "validator_findings": verification.get("integrity", {}).get("finding_count"),
        },
        "data_quality": v2_manifest.get("data_quality"),
        "comparison": {
            "checks_passed": counts.get("PASS", 0),
            "checks_not_applicable": counts.get("NOT_APPLICABLE", 0),
            "checks_failed": counts.get("FAIL", 0),
            "checks_not_evaluated": counts.get("NOT_EVALUATED", 0),
            "parity_rule_count": len(comparison_manifest.get("parity_rules", {})),
        },
        "dashboard": {
            "operating_mode": dashboard_data.get("operating_mode"),
            "page_count": dashboard_data.get("page_count"),
            "visual_count": sum(len(page.get("visuals", [])) for page in dashboard_data.get("pages", [])),
            "production_realtime_claim": False,
            "power_bi_artifact_claim": False,
        },
        "presentation_evidence": {
            "html_dashboard_preview_count": len(html_preview_rows),
            "html_dashboard_visual_manifest": {
                "path": HTML_VISUAL_MANIFEST.as_posix(),
                "sha256": sha256_file(root / HTML_VISUAL_MANIFEST),
                "power_bi_artifact_claim": False,
            },
            "mermaid_diagram_count": len(diagram_rows),
            "mermaid_render_manifest": {
                "path": DIAGRAM_RENDER_MANIFEST.as_posix(),
                "sha256": sha256_file(root / DIAGRAM_RENDER_MANIFEST),
            },
            "log_index_entry_count": len(log_index_rows),
            "log_index": {
                "path": LOG_INDEX.as_posix(),
                "sha256": sha256_file(root / LOG_INDEX),
            },
        },
        "portable_release_files": {
            "analytical_workbook": {
                "path": workbook.relative_to(root).as_posix(),
                "bytes": workbook.stat().st_size,
                "sha256": sha256_file(workbook),
                "worksheet_count": 7,
            },
            "screenshot_manifest": {
                "path": SCREENSHOT_MANIFEST.as_posix(),
                "sha256": sha256_file(root / SCREENSHOT_MANIFEST),
            },
            "verification_summary": {
                "path": VERIFICATION_SUMMARY.as_posix(),
                "sha256": sha256_file(root / VERIFICATION_SUMMARY),
            },
            "sbom": {
                "path": SBOM_PATH.as_posix(),
                "sha256": sha256_file(root / SBOM_PATH),
                "format": "CycloneDX 1.5",
            },
        },
        "limitations": [
            "All published analytical evidence uses a deterministic synthetic 32-row fixture, not production telemetry.",
            "The Power BI material is a verified static build specification; no fabricated PBIX binary is claimed.",
            "The dashboard is a local static reference and is not a production real-time service.",
            "The V1 baseline is declared/reconstructed and is not proof of historical production deployment.",
        ],
        "truth_statement": (
            "This release is a reproducible, dependency-free reference implementation and evidence pack. "
            "Its synthetic-data and deployment limitations remain explicit."
        ),
    }


def build_repository_manifest(root: Path, generated_at: str) -> tuple[list[dict[str, Any]], int]:
    records: list[dict[str, Any]] = []
    total_bytes = 0
    for path in sorted(repository_files(root), key=lambda value: value.relative_to(root).as_posix()):
        relative = path.relative_to(root).as_posix()
        stat = path.stat()
        records.append({
            "path": relative,
            "size_bytes": stat.st_size,
            "sha256": sha256_file(path),
            "media_type": media_type(path),
            "category": category(relative),
            "generated_evidence": relative.startswith("artifacts/"),
        })
        total_bytes += stat.st_size
    json_payload = {
        "schema_version": "1.0.0",
        "artifact_type": "machine-generated-repository-manifest",
        "generated_at_utc": generated_at,
        "repository_name": root.name,
        "hash_algorithm": "SHA-256",
        "file_count": len(records),
        "total_bytes": total_bytes,
        "excluded_paths": sorted(MANIFEST_EXCLUSIONS),
        "excluded_cache_parts": sorted(IGNORED_PARTS),
        "files": records,
    }
    atomic_json(root / REPOSITORY_MANIFEST_JSON, json_payload)
    fieldnames = ["path", "size_bytes", "sha256", "media_type", "category", "generated_evidence"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    atomic_text(root / REPOSITORY_MANIFEST_CSV, output.getvalue())
    return records, total_bytes


def build_release_checksums(root: Path) -> int:
    release = root / RELEASE_ROOT
    checksum = root / RELEASE_CHECKSUMS
    files = sorted(
        (
            path for path in release.rglob("*")
            if path.is_file()
            and path.resolve() != checksum.resolve()
            and not any(part in IGNORED_PARTS for part in path.relative_to(release).parts)
            and path.suffix.lower() not in IGNORED_SUFFIXES
        ),
        key=lambda value: value.relative_to(release).as_posix(),
    )
    lines = [f"{sha256_file(path)}  {path.relative_to(release).as_posix()}" for path in files]
    atomic_text(checksum, "\n".join(lines) + "\n")
    return len(lines)


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root; defaults to the parent of tools.",
    )
    return value


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"FAIL: repository root does not exist: {root}", file=sys.stderr)
        return 2
    verification_path = root / VERIFICATION_SUMMARY
    if not verification_path.is_file():
        print("FAIL: run tools/run_release_verification.py first", file=sys.stderr)
        return 2
    verification = load_json(verification_path)
    if verification.get("overall_status") != "PASS":
        print("FAIL: release verification is not PASS", file=sys.stderr)
        return 1

    v1_dir = sole_directory(root / "artifacts/runs/v1", "V1")
    v2_dir = sole_directory(root / "artifacts/runs/v2", "V2")
    comparison_dir = sole_directory(root / "artifacts/comparisons", "comparison")

    screenshot_manifest = build_screenshot_manifest(root, v2_dir, comparison_dir)
    atomic_json(root / SCREENSHOT_MANIFEST, screenshot_manifest)
    sbom = build_sbom(root, v2_dir)
    atomic_json(root / SBOM_PATH, sbom)
    release_summary = build_release_summary(
        root, v1_dir, v2_dir, comparison_dir, verification,
    )
    atomic_json(root / RELEASE_SUMMARY, release_summary)
    if release_summary["overall_status"] != "PASS":
        print("FAIL: one or more release evidence gates did not pass", file=sys.stderr)
        return 1

    generated_at = utc_now()
    records, total_bytes = build_repository_manifest(root, generated_at)
    checksum_entries = build_release_checksums(root)
    print(
        "Release evidence: PASS; "
        f"repository_files={len(records)}; repository_bytes={total_bytes}; "
        f"release_checksum_entries={checksum_entries}; screenshots={len(screenshot_manifest['screenshots'])}"
    )
    print(f"Release summary: {root / RELEASE_SUMMARY}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
