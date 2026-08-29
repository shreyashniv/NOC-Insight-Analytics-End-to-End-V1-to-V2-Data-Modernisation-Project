#!/usr/bin/env python3
"""Dependency-free, fail-closed repository release validator."""

from __future__ import annotations

import argparse
import ast
from collections import Counter
import csv
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import tomllib
from typing import Any, Mapping, Sequence


IGNORED_PARTS = {
    ".git", ".idea", ".pytest_cache", ".ruff_cache", ".venv", "node_modules",
    "__pycache__", ".spreadsheet_work",
}
IGNORED_SUFFIXES = {".pyc", ".pyo", ".tmp", ".swp"}
TEXT_SUFFIXES = {
    ".cfg", ".csv", ".dax", ".env", ".ini", ".json", ".jsonl", ".m", ".md",
    ".ps1", ".py", ".sh", ".sql", ".svg", ".toml", ".txt", ".yaml", ".yml",
}
RELATIONSHIPS = {
    "PARITY_REQUIRED", "INTENDED_CORRECTION", "V2_EXTENSION", "V1_RETIRED",
    "NOT_APPLICABLE",
}
DELIVERY_STATUSES = {
    "NOT_STARTED", "IN_PROGRESS", "IMPLEMENTED", "VERIFIED", "DEFERRED",
    "BLOCKED_MISSING_DATA", "NOT_APPLICABLE", "STATIC_BUILD_SPECIFICATION",
}
PAR_IDS = {f"PAR-{number:03d}" for number in range(1, 11)}
V2_RULE_IDS = {
    "ING-001", "ING-002", "CON-001", "CON-002", "KEY-001", "KEY-002",
    "DOM-001", "DOM-002", "NUM-001", "TIME-001", "TIME-003", "DER-001",
    "LIN-001", "TRN-001", "PRIV-001", "REF-001", "REC-001",
}


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str


class DuplicateKeyError(ValueError):
    pass


def no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for key, value in pairs:
        if key in output:
            raise DuplicateKeyError(f"duplicate key {key!r}")
        output[key] = value
    return output


def load_json(path: Path) -> Any:
    return json.loads(
        path.read_text(encoding="utf-8-sig"),
        object_pairs_hook=no_duplicate_keys,
    )


def file_hash(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


class Validator:
    def __init__(
        self,
        root: Path,
        *,
        require_runtime_evidence: bool = True,
        allow_regenerating_release_evidence: bool = False,
    ) -> None:
        self.root = root.resolve()
        self.require_runtime_evidence = require_runtime_evidence
        self.allow_regenerating_release_evidence = allow_regenerating_release_evidence
        self.findings: list[Finding] = []
        self.stats: Counter[str] = Counter()
        self.files = sorted(
            (
                path for path in self.root.rglob("*")
                if path.is_file()
                and not any(part in IGNORED_PARTS for part in path.relative_to(self.root).parts)
                and path.suffix.lower() not in IGNORED_SUFFIXES
            ),
            key=lambda item: item.relative_to(self.root).as_posix(),
        )

    def rel(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def fail(self, code: str, path: Path, message: str) -> None:
        self.findings.append(Finding(code, self.rel(path), message))

    def check_layout(self) -> None:
        directories = [
            ".github/workflows", "V1_operational_baseline",
            "V2_modernisation_analytics", "comparison", "shared/data/contracts",
            "shared/data/sample", "docs/diagrams", "docs/governance/adrs",
            "docs/runbooks", "docs/v1-v2", "V2_modernisation_analytics/bi",
            "V2_modernisation_analytics/bi/screenshots/html_reference",
            "docs/diagrams/rendered", "examples/sample_logs_only", "logs",
            "scripts", "tools",
            "artifacts/runs/v1", "artifacts/runs/v2", "artifacts/comparisons",
        ]
        files = [
            ".gitattributes", ".gitignore", "README.md", "EVIDENCE_INDEX.md",
            "LICENSE", "NOTICE",
            "AUTHORS.md", "AUTHENTICITY.md", "CHANGELOG.md", "CODE_OF_CONDUCT.md",
            "CONTRIBUTING.md", "DATA_PROVENANCE.md", "ROADMAP.md", "SECURITY.md",
            "V1_operational_baseline/README.md",
            "V1_operational_baseline/VERSION.md",
            "V1_operational_baseline/BASELINE_MANIFEST.json",
            "V2_modernisation_analytics/README.md",
            "V2_modernisation_analytics/VERSION.md",
            "V2_modernisation_analytics/pyproject.toml",
            "V2_modernisation_analytics/requirements.lock",
            "V2_modernisation_analytics/config/settings.toml",
            "V2_modernisation_analytics/config/curated_ticket_contract.yaml",
            "V2_modernisation_analytics/config/data_quality.yaml",
            "V2_modernisation_analytics/src/noc_insight/cli.py",
            "V2_modernisation_analytics/src/noc_insight/etl/pipeline.py",
            "V2_modernisation_analytics/src/noc_insight/etl/transform.py",
            "V2_modernisation_analytics/src/noc_insight/etl/validate.py",
            "comparison/README.md", "comparison/config/parity.yaml",
            "comparison/config/approved_differences.json",
            "comparison/scripts/comparison_engine.py",
            "shared/README.md",
            "shared/data/contracts/tickets_source.schema.json",
            "shared/data/sample/canonical_ticket_snapshot.csv",
            "shared/data/sample/SHA256SUMS",
            "docs/README.md", "docs/evidence-index.md", "docs/diagrams/README.md",
            "docs/diagrams/gallery.md", "docs/diagrams/render_manifest.csv",
            "docs/runbooks/operations.md",
            "docs/v1-v2/component-mapping.csv",
            "docs/v1-v2/schema-mapping.csv",
            "docs/v1-v2/transformation-mapping.csv",
            "docs/v1-v2/kpi-mapping.csv",
            "docs/v1-v2/dashboard-mapping.csv",
            "docs/v1-v2/parity-policy.md",
            "docs/v1-v2/comparison-runbook.md",
            "docs/v1-v2/acceptance-criteria.md",
            "docs/governance/decision-log.md",
            "docs/governance/release-register.md",
            "docs/governance/risk-and-issues-register.md",
            "V2_modernisation_analytics/bi/README.md",
            "V2_modernisation_analytics/bi/screenshots/README.md",
            "V2_modernisation_analytics/bi/screenshots/html_reference/README.md",
            "V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md",
            "V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv",
            "examples/sample_logs_only/README.md",
            "logs/README.md", "logs/LOG_INDEX.csv",
            "scripts/run_v1.py", "scripts/run_v2.py",
            "scripts/compare_v1_v2.py", "scripts/run_all.py",
            "scripts/build_release_dashboard.py",
            "artifacts/runs/v1/.gitkeep", "artifacts/runs/v2/.gitkeep",
            "artifacts/comparisons/.gitkeep", "artifacts/tmp/.gitkeep",
            "tools/README.md", "tools/validate_repository.py",
        ]
        for name in directories:
            if not (self.root / name).is_dir():
                self.fail("LAYOUT-001", self.root / name, "Required directory is missing.")
        for name in files:
            if not (self.root / name).is_file():
                self.fail("LAYOUT-002", self.root / name, "Required file is missing.")
        self.stats["required_paths"] = len(directories) + len(files)

        allowed = {
            ".github", "artifacts", "comparison", "docs", "examples", "logs",
            "scripts", "shared", "tools", "V1_operational_baseline",
            "V2_modernisation_analytics",
        }
        forbidden = {
            "v1", "v2", "src", "etl", "data", "dashboard", "notebooks",
            "github", "workflows", "nocinsight",
        }
        for path in (item for item in self.root.iterdir() if item.is_dir()):
            if path.name == ".git":
                continue
            if path.name not in allowed:
                self.fail(
                    "LAYOUT-003", path,
                    "Unexpected top-level directory competes with authoritative boundaries.",
                )
            if not path.name.startswith(".") and re.sub(r"[^a-z0-9]", "", path.name.lower()) in forbidden:
                self.fail("LAYOUT-004", path, "Forbidden duplicate active implementation.")

    def check_files_and_parsing(self) -> None:
        workflow_root = self.root / ".github/workflows"
        for path in self.files:
            self.stats["candidate_files"] += 1
            if path.name != ".gitkeep" and path.stat().st_size == 0:
                self.fail("FILE-001", path, "Zero-byte candidate file is not allowed.")
            suffix = path.suffix.lower()
            try:
                if suffix == ".json":
                    load_json(path)
                    self.stats["json_files"] += 1
                elif suffix in {".yaml", ".yml"} and not is_inside(path, workflow_root):
                    if not isinstance(load_json(path), (dict, list)):
                        raise ValueError("root is not an object or array")
                    self.stats["json_compatible_yaml_files"] += 1
                elif suffix == ".jsonl":
                    count = 0
                    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                        if not line.strip():
                            continue
                        if not isinstance(json.loads(line, object_pairs_hook=no_duplicate_keys), dict):
                            raise ValueError(f"line {number} is not an object")
                        count += 1
                    if count == 0:
                        raise ValueError("no JSONL records")
                    self.stats["jsonl_files"] += 1
                elif suffix == ".toml":
                    tomllib.loads(path.read_text(encoding="utf-8-sig"))
                    self.stats["toml_files"] += 1
                elif suffix == ".csv":
                    with path.open(encoding="utf-8-sig", newline="") as handle:
                        rows = list(csv.reader(handle))
                    if not rows or not rows[0] or any(not name.strip() for name in rows[0]):
                        raise ValueError("missing CSV header")
                    if len(rows[0]) != len(set(rows[0])):
                        raise ValueError("duplicate CSV header")
                    width = len(rows[0])
                    for number, row in enumerate(rows[1:], 2):
                        if row and len(row) != width:
                            raise ValueError(f"row {number} has {len(row)} cells, expected {width}")
                    self.stats["csv_files"] += 1
            except (OSError, UnicodeError, ValueError, json.JSONDecodeError, tomllib.TOMLDecodeError) as exc:
                self.fail(
                    "PARSE-001", path,
                    f"Structured file does not parse: {type(exc).__name__}: {exc}",
                )

    def check_workflows(self) -> None:
        root = self.root / ".github/workflows"
        if not root.is_dir():
            return
        workflows = sorted([*root.glob("*.yml"), *root.glob("*.yaml")])
        actual = {re.sub(r"[^a-z0-9]", "", path.stem.lower()) for path in workflows}
        expected = {
            "repositoryintegrity", "v1baselinevalidation", "v2qualitypipeline",
            "v1v2reconciliation", "release",
        }
        for missing in sorted(expected - actual):
            self.fail("CI-001", root, f"Required workflow is missing: {missing}.")
        for path in workflows:
            text = path.read_text(encoding="utf-8-sig")
            if re.search(r"\|\|\s*true\b", text):
                self.fail("CI-002", path, "Workflow masks a failure with '|| true'.")
            if re.search(r"(?im)^\s*continue-on-error\s*:\s*true\s*$", text):
                self.fail("CI-003", path, "Workflow enables continue-on-error.")
            if "continue_on_error" in text.lower():
                self.fail("CI-003", path, "Workflow contains a failure-masking flag.")
            if not re.search(
                r"(?ims)^\s*permissions\s*:\s*(?:\r?\n\s+contents\s*:\s*read\b|\{[^}]*contents\s*:\s*read[^}]*\})",
                text,
            ):
                self.fail("CI-004", path, "Workflow lacks read-only contents permission.")
            if re.search(r"(?im)(?:^|[/\\])github[/\\]workflows", text):
                self.fail("CI-005", path, "Use .github/workflows, not github/workflows.")
            for action, reference in re.findall(r"(?im)^\s*uses:\s*([^@\s]+)@([^\s#]+)", text):
                if not re.fullmatch(r"[0-9a-f]{40}", reference):
                    self.fail("CI-006", path, f"Action {action} is not pinned to a full commit SHA.")
        self.stats["workflow_files"] = len(workflows)

    def check_docs_and_mappings(self) -> None:
        fence = chr(96) * 3
        pattern = re.compile("^" + re.escape(fence) + r"mermaid[ \t]*$", re.MULTILINE)
        diagrams = sum(
            len(pattern.findall(path.read_text(encoding="utf-8-sig")))
            for path in self.files if path.suffix.lower() == ".md"
        )
        self.stats["mermaid_blocks"] = diagrams
        if diagrams != 11:
            self.fail(
                "DOC-001", self.root / "docs/diagrams",
                f"Expected exactly 11 Mermaid blocks; found {diagrams}.",
            )

        visual_manifest = (
            self.root / "V2_modernisation_analytics/bi/screenshots/"
            "html_reference/visual_manifest.csv"
        )
        if visual_manifest.is_file():
            with visual_manifest.open(encoding="utf-8-sig", newline="") as handle:
                visual_reader = csv.DictReader(handle)
                visual_headers = set(visual_reader.fieldnames or [])
                visual_rows = list(visual_reader)
            required_visual_headers = {
                "page_id", "page_title", "filename", "evidence_class",
                "source_dashboard", "v2_run_id", "comparison_id", "captured_utc",
                "capture_tool", "width_px", "height_px", "sha256", "power_bi_claim",
            }
            if required_visual_headers - visual_headers:
                self.fail(
                    "DOC-002", visual_manifest,
                    "Visual manifest headers are incomplete.",
                )
            if len(visual_rows) != 8 or len({row.get("page_id") for row in visual_rows}) != 8:
                self.fail(
                    "DOC-003", visual_manifest,
                    "Visual manifest must contain exactly eight unique dashboard pages.",
                )
            for row in visual_rows:
                image_path = visual_manifest.parent / (row.get("filename") or "")
                if not image_path.is_file():
                    self.fail("DOC-004", image_path, "Dashboard preview image is missing.")
                    continue
                if file_hash(image_path) != (row.get("sha256") or "").lower():
                    self.fail("DOC-005", image_path, "Dashboard preview SHA-256 does not match its manifest.")
                if row.get("power_bi_claim", "").lower() != "false":
                    self.fail("DOC-006", visual_manifest, "HTML previews must not claim Power BI provenance.")
                if row.get("evidence_class") != "HTML_REFERENCE_PREVIEW":
                    self.fail("DOC-007", visual_manifest, "HTML preview evidence class is invalid.")
            self.stats["dashboard_preview_images"] = len(visual_rows)

        render_manifest = self.root / "docs/diagrams/render_manifest.csv"
        if render_manifest.is_file():
            with render_manifest.open(encoding="utf-8-sig", newline="") as handle:
                render_reader = csv.DictReader(handle)
                render_headers = set(render_reader.fieldnames or [])
                render_rows = list(render_reader)
            required_render_headers = {
                "diagram_id", "title", "source_path", "source_sha256", "renderer",
                "renderer_version", "png_path", "png_sha256", "svg_path", "svg_sha256",
                "evidence_class",
            }
            if required_render_headers - render_headers:
                self.fail("DOC-008", render_manifest, "Diagram render manifest headers are incomplete.")
            if len(render_rows) != 11 or len({row.get("diagram_id") for row in render_rows}) != 11:
                self.fail("DOC-009", render_manifest, "Render manifest must contain exactly eleven unique diagrams.")
            for row in render_rows:
                source_path = self.root / (row.get("source_path") or "")
                if not source_path.is_file() or file_hash(source_path) != (row.get("source_sha256") or "").lower():
                    self.fail("DOC-010", source_path, "Diagram source identity does not match the render manifest.")
                for path_column, hash_column in (("png_path", "png_sha256"), ("svg_path", "svg_sha256")):
                    render_path = self.root / (row.get(path_column) or "")
                    if not render_path.is_file():
                        self.fail("DOC-011", render_path, "Rendered diagram file is missing.")
                    elif file_hash(render_path) != (row.get(hash_column) or "").lower():
                        self.fail("DOC-012", render_path, "Rendered diagram SHA-256 does not match its manifest.")
            self.stats["rendered_diagrams"] = len(render_rows)

        log_index = self.root / "logs/LOG_INDEX.csv"
        if log_index.is_file():
            with log_index.open(encoding="utf-8-sig", newline="") as handle:
                log_reader = csv.DictReader(handle)
                log_headers = set(log_reader.fieldnames or [])
                log_rows = list(log_reader)
            required_log_headers = {
                "index_id", "evidence_class", "evidence_area", "current_identity",
                "path", "format", "producer", "authoritative_for", "notes",
            }
            if required_log_headers - log_headers:
                self.fail("DOC-013", log_index, "Log index headers are incomplete.")
            index_ids = [row.get("index_id") for row in log_rows]
            if not log_rows or any(not value for value in index_ids) or len(index_ids) != len(set(index_ids)):
                self.fail("DOC-014", log_index, "Log index IDs must be populated and unique.")
            for row in log_rows:
                indexed_path = self.root / (row.get("path") or "")
                if not indexed_path.exists():
                    indexed_relative = indexed_path.relative_to(self.root).as_posix()
                    if (
                        self.allow_regenerating_release_evidence
                        and indexed_relative.startswith("artifacts/release/verification/")
                    ):
                        continue
                    self.fail("DOC-015", indexed_path, "Log or evidence index target is missing.")
            self.stats["log_index_entries"] = len(log_rows)

        specs = {
            "component-mapping.csv": (
                {"component_id", "capability", "v1_authority", "v1_status",
                 "v2_authority", "delivery_status", "relationship_status", "parity_requirement",
                 "evidence_contract", "decision_id", "owner", "notes"},
                "component_id", ("delivery_status",),
            ),
            "schema-mapping.csv": (
                {"mapping_id", "source_field", "source_type", "nullable", "v1_target",
                 "v1_type", "v1_rule", "v2_target", "v2_type", "v2_rule",
                 "relationship_status", "parity", "delivery_status", "evidence", "notes"},
                "mapping_id", ("delivery_status",),
            ),
            "transformation-mapping.csv": (
                {"transformation_id", "output_field", "source_fields", "v1_behaviour",
                 "v2_rule_version", "v2_logic", "relationship_status", "determinism",
                 "null_policy", "failure_policy", "test_evidence", "delivery_status", "notes"},
                "transformation_id", ("delivery_status",),
            ),
            "kpi-mapping.csv": (
                {"kpi_id", "kpi_name", "grain", "definition", "numerator",
                 "denominator", "v1_reference", "v2_field_or_logic",
                 "power_bi_measure", "relationship_status", "parity_rule", "tolerance",
                 "delivery_status", "evidence", "decision_id", "limitations"},
                "kpi_id", ("delivery_status",),
            ),
            "dashboard-mapping.csv": (
                {"dashboard_map_id", "v1_question_or_output", "v1_evidence",
                 "v2_page", "v2_visual_or_section", "v2_measures", "relationship_status",
                 "delivery_status", "power_bi_delivery_status", "acceptance_evidence",
                 "decision_id", "notes"},
                "dashboard_map_id", ("delivery_status", "power_bi_delivery_status"),
            ),
        }
        schema_rows: list[dict[str, str]] = []
        for name, (required, identity, status_columns) in specs.items():
            path = self.root / "docs/v1-v2" / name
            if not path.is_file():
                continue
            with path.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                headers = list(reader.fieldnames or [])
                rows = [{key: (value or "").strip() for key, value in row.items()} for row in reader]
            if required - set(headers):
                self.fail(
                    "MAP-001", path,
                    "Missing headers: " + ", ".join(sorted(required - set(headers))),
                )
            values = [row.get(identity, "") for row in rows]
            if not rows or any(not value for value in values) or len(values) != len(set(values)):
                self.fail("MAP-002", path, f"{identity} must be populated and unique.")
            invalid_relationships = sorted(
                {row.get("relationship_status", "") for row in rows} - RELATIONSHIPS
            )
            if invalid_relationships:
                self.fail(
                    "MAP-003", path,
                    "Invalid relationship values: " + ", ".join(invalid_relationships),
                )
            for column in status_columns:
                invalid = sorted({
                    row.get(column, "") for row in rows
                    if row.get(column, "") not in DELIVERY_STATUSES
                })
                if invalid:
                    self.fail(
                        "MAP-004", path,
                        f"Invalid {column} values: " + ", ".join(invalid),
                    )
            if name == "schema-mapping.csv":
                schema_rows = rows
            self.stats["mapping_rows"] += len(rows)
        schema_path = self.root / "shared/data/contracts/tickets_source.schema.json"
        if schema_path.is_file() and schema_rows:
            required_fields = set(load_json(schema_path).get("required", []))
            mapped = {
                row.get("source_field", "") for row in schema_rows
                if row.get("source_field", "") not in {"DERIVED", "RUNTIME", "NOT_APPLICABLE"}
            }
            if mapped - required_fields:
                self.fail(
                    "MAP-005", self.root / "docs/v1-v2/schema-mapping.csv",
                    "Unknown source fields: " + ", ".join(sorted(mapped - required_fields)),
                )
            if required_fields - mapped:
                self.fail(
                    "MAP-006", self.root / "docs/v1-v2/schema-mapping.csv",
                    "Unmapped source fields: " + ", ".join(sorted(required_fields - mapped)),
                )

    def parity_declarations(self, value: Any) -> list[str]:
        output: list[str] = []
        if isinstance(value, dict):
            rule_id = value.get("rule_id")
            if isinstance(rule_id, str) and re.fullmatch(r"PAR-\d{3}", rule_id):
                output.append(rule_id)
            for child in value.values():
                output.extend(self.parity_declarations(child))
        elif isinstance(value, list):
            for child in value:
                output.extend(self.parity_declarations(child))
        return output

    def check_rules(self) -> None:
        dq_path = self.root / "V2_modernisation_analytics/config/data_quality.yaml"
        if dq_path.is_file():
            identifiers = [
                str(item.get("rule_id", ""))
                for item in load_json(dq_path).get("rules", [])
                if isinstance(item, dict)
            ]
            if len(identifiers) != len(set(identifiers)):
                self.fail("RULE-001", dq_path, "V2 DQ rule IDs are not unique.")
            if set(identifiers) != V2_RULE_IDS:
                self.fail(
                    "RULE-002", dq_path,
                    f"V2 DQ catalogue mismatch; missing={sorted(V2_RULE_IDS - set(identifiers))}, "
                    f"unexpected={sorted(set(identifiers) - V2_RULE_IDS)}.",
                )
            if set(identifiers) & PAR_IDS:
                self.fail("RULE-003", dq_path, "PAR rules must remain comparison-only.")

        declarations: list[str] = []
        config_root = self.root / "comparison/config"
        if config_root.is_dir():
            for path in sorted([*config_root.glob("*.json"), *config_root.glob("*.yaml")]):
                try:
                    declarations.extend(self.parity_declarations(load_json(path)))
                except (OSError, ValueError, json.JSONDecodeError):
                    pass
        counts = Counter(declarations)
        missing = sorted(PAR_IDS - set(counts))
        repeated = sorted(rule_id for rule_id, count in counts.items() if count != 1)
        if missing or repeated:
            self.fail(
                "PARITY-001", config_root,
                f"Declare PAR-001..PAR-010 once; missing={missing}, repeated={repeated}.",
            )
        engine = self.root / "comparison/scripts/comparison_engine.py"
        if engine.is_file():
            implemented = set(re.findall(r"PAR-\d{3}", engine.read_text(encoding="utf-8-sig")))
            if PAR_IDS - implemented:
                self.fail(
                    "PARITY-002", engine,
                    "Engine lacks: " + ", ".join(sorted(PAR_IDS - implemented)),
                )
        self.stats["parity_declarations"] = len(declarations)

    def check_text_safety(self) -> None:
        assignment = re.compile(
            r"(?i)\b(?:password|passwd|api[_-]?key|access[_-]?token|client[_-]?secret|secret)\b"
            r"\s*[:=]\s*[\"']?([^\s\"'#]{8,})"
        )
        credentials = [
            ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
            ("cloud-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
            ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
            ("credential-url", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^@\s/]+@", re.I)),
        ]
        personal_paths = [
            re.compile(r"(?i)\b[A-Z]:\\Users\\[^\\\s]+\\"),
            re.compile(r"/Users/[^/\s]+/"), re.compile(r"/home/[^/\s]+/"),
        ]
        placeholders = {
            "example", "placeholder", "replace", "dummy", "changeme", "not-set",
            "not_set", "redacted", "your_", "$" + "{", "<",
        }
        for path in self.files:
            if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {
                ".env.example", "NOTICE",
            }:
                continue
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            for number, line in enumerate(text.splitlines(), 1):
                match = assignment.search(line)
                if match and not any(marker in match.group(1).lower() for marker in placeholders):
                    self.fail(
                        "SAFE-001", path,
                        f"Possible credential assignment at line {number}; value suppressed.",
                    )
                for label, pattern in credentials:
                    if pattern.search(line):
                        self.fail(
                            "SAFE-002", path,
                            f"Possible {label} at line {number}; value suppressed.",
                        )
                if path.resolve() != Path(__file__).resolve() and any(
                    pattern.search(line) for pattern in personal_paths
                ):
                    self.fail(
                        "PORT-001", path,
                        f"Personal absolute path at line {number}; value suppressed.",
                    )
        self.stats["safety_files"] = sum(
            path.suffix.lower() in TEXT_SUFFIXES for path in self.files
        )

    def check_samples(self) -> None:
        root = self.root / "examples/sample_logs_only"
        if not root.is_dir():
            return
        files = [path for path in root.rglob("*") if path.is_file()]
        text = "\n".join(
            path.read_text(encoding="utf-8-sig") for path in files
            if path.suffix.lower() in TEXT_SUFFIXES or path.name == "README.md"
        )
        if "NOT RUNTIME EVIDENCE" not in text:
            self.fail("SAMPLE-001", root, "Missing NOT RUNTIME EVIDENCE label.")
        if not re.search(r"(?i)(?:sample\s*=\s*true|[\"']sample[\"']\s*:\s*true)", text):
            self.fail("SAMPLE-002", root, "Missing sample=true label.")
        for path in files:
            if path.suffix.lower() != ".jsonl":
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                if line.strip() and json.loads(line).get("sample") is not True:
                    self.fail(
                        "SAMPLE-003", path,
                        f"JSONL record {number} lacks Boolean sample=true.",
                    )
        self.stats["sample_files"] = len(files)

    def validate_scalar(
        self, path: Path, row_number: int, field: str, text: str,
        definition: Mapping[str, Any],
    ) -> None:
        declared = definition.get("type")
        types = set(declared if isinstance(declared, list) else [declared])
        if text == "":
            if "null" not in types:
                self.fail(
                    "FIXTURE-004", path,
                    f"Row {row_number} {field} is blank but not nullable.",
                )
            return
        if "boolean" in types and text.lower() not in {"true", "false"}:
            self.fail("FIXTURE-005", path, f"Row {row_number} {field} is not Boolean.")
        if "number" in types or "integer" in types:
            try:
                number = Decimal(text)
                if not number.is_finite():
                    raise InvalidOperation
                if "integer" in types and number != number.to_integral_value():
                    raise InvalidOperation
                if "minimum" in definition and number < Decimal(str(definition["minimum"])):
                    raise InvalidOperation
                if "maximum" in definition and number > Decimal(str(definition["maximum"])):
                    raise InvalidOperation
                if "exclusiveMinimum" in definition and number <= Decimal(str(definition["exclusiveMinimum"])):
                    raise InvalidOperation
            except InvalidOperation:
                self.fail(
                    "FIXTURE-006", path,
                    f"Row {row_number} {field} violates numeric bounds.",
                )
        allowed = {str(value) for value in definition.get("enum", []) if value is not None}
        if allowed and text not in allowed:
            self.fail("FIXTURE-007", path, f"Row {row_number} {field} is outside its domain.")
        if "const" in definition and text != str(definition["const"]):
            self.fail("FIXTURE-008", path, f"Row {row_number} {field} violates const.")
        if definition.get("pattern") and not re.fullmatch(str(definition["pattern"]), text):
            self.fail("FIXTURE-009", path, f"Row {row_number} {field} violates pattern.")
        if definition.get("format") == "date-time":
            try:
                parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    raise ValueError
            except ValueError:
                self.fail("FIXTURE-010", path, f"Row {row_number} {field} is not UTC.")

    def check_fixture_and_contracts(self) -> None:
        source = self.root / "shared/data/sample/canonical_ticket_snapshot.csv"
        schema_path = self.root / "shared/data/contracts/tickets_source.schema.json"
        baseline_path = self.root / "V1_operational_baseline/BASELINE_MANIFEST.json"
        contract_path = self.root / "V2_modernisation_analytics/config/curated_ticket_contract.yaml"
        transform_path = self.root / "V2_modernisation_analytics/src/noc_insight/etl/transform.py"
        if not all(path.is_file() for path in (
            source, schema_path, baseline_path, contract_path, transform_path,
        )):
            return
        schema = load_json(schema_path)
        baseline = load_json(baseline_path)
        contract = load_json(contract_path)
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fields, rows = list(reader.fieldnames or []), list(reader)
        required = list(schema.get("required", []))
        if fields != required:
            self.fail("FIXTURE-001", source, "CSV header differs from source contract order.")
        expected_rows = baseline.get("canonical_source", {}).get("expected_rows")
        if not isinstance(expected_rows, int) or len(rows) != expected_rows:
            self.fail(
                "FIXTURE-002", source,
                f"Row count {len(rows)} differs from baseline expected_rows={expected_rows}.",
            )
        keys = [row.get("ticket_id", "") for row in rows]
        if any(not key for key in keys) or len(keys) != len(set(keys)):
            self.fail("FIXTURE-003", source, "ticket_id must be populated and unique.")
        properties = schema.get("properties", {})
        for number, row in enumerate(rows, 2):
            for field in required:
                self.validate_scalar(source, number, field, row.get(field, ""), properties.get(field, {}))
            terminal = row.get("status") in {"Resolved", "Closed"}
            if terminal != bool(row.get("resolved_at_utc")):
                self.fail("FIXTURE-011", source, f"Row {number} status/timestamp mismatch.")
            if terminal != bool(row.get("resolution_minutes")):
                self.fail("FIXTURE-012", source, f"Row {number} status/duration mismatch.")
        if baseline.get("canonical_source", {}).get("sha256") != file_hash(source):
            self.fail("FIXTURE-013", baseline_path, "Canonical source SHA-256 mismatch.")
        if schema.get("x-data-classification") != "SYNTHETIC_PUBLIC_TRAINING":
            self.fail("FIXTURE-014", schema_path, "Synthetic classification is missing.")
        if not contract.get("synthetic_data_only"):
            self.fail("CONTRACT-001", contract_path, "synthetic_data_only must be true.")
        if list(contract.get("source_required_fields", [])) != required:
            self.fail("CONTRACT-002", contract_path, "V2/source required fields differ.")

        curated_fields: list[str] = []
        try:
            tree = ast.parse(transform_path.read_text(encoding="utf-8-sig"))
            for node in tree.body:
                if isinstance(node, ast.Assign) and any(
                    isinstance(target, ast.Name) and target.id == "CURATED_FIELDS"
                    for target in node.targets
                ):
                    value = ast.literal_eval(node.value)
                    if isinstance(value, list):
                        curated_fields = value
                        break
            if not curated_fields:
                raise ValueError("CURATED_FIELDS not found")
        except (SyntaxError, ValueError) as exc:
            self.fail("CONTRACT-003", transform_path, f"Cannot inspect CURATED_FIELDS: {exc}.")
        declared_output = list(contract.get("output_fields", []))
        expected = set(required) | set(contract.get("derived_fields", []))
        if declared_output != curated_fields:
            self.fail(
                "CONTRACT-004", transform_path,
                "Declared output_fields must exactly match CURATED_FIELDS order.",
            )
        if expected != set(declared_output) or len(declared_output) != 36:
            self.fail("CONTRACT-008", contract_path, "Source and derived fields must form the exact 36-column output contract.")
        if len(curated_fields) != len(set(curated_fields)):
            self.fail("CONTRACT-005", transform_path, "CURATED_FIELDS contains duplicates.")
        run_root = self.root / "artifacts/runs/v2"
        if run_root.is_dir():
            for curated in run_root.rglob("curated_tickets.csv"):
                with curated.open(encoding="utf-8-sig", newline="") as handle:
                    reader = csv.DictReader(handle)
                    published_header, published_rows = list(reader.fieldnames or []), list(reader)
                if published_header != curated_fields:
                    self.fail("CONTRACT-006", curated, "Published curated header differs.")
                published_keys = [row.get("ticket_id", "") for row in published_rows]
                if any(not key for key in published_keys) or len(published_keys) != len(set(published_keys)):
                    self.fail("CONTRACT-007", curated, "Published ticket_id is not unique.")
        self.stats["fixture_rows"] = len(rows)

    def check_checksums(self) -> None:
        for checksum in (path for path in self.files if path.name == "SHA256SUMS"):
            seen: set[str] = set()
            lines = checksum.read_text(encoding="utf-8-sig").splitlines()
            if not lines:
                self.fail("HASH-001", checksum, "Checksum file is empty.")
            for number, line in enumerate(lines, 1):
                if not line.strip():
                    continue
                match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
                if not match:
                    self.fail("HASH-002", checksum, f"Malformed line {number}.")
                    continue
                digest, relative = match.groups()
                if relative in seen:
                    self.fail("HASH-003", checksum, f"Duplicate target at line {number}.")
                    continue
                seen.add(relative)
                relative_path = Path(relative)
                target = (checksum.parent / relative_path).resolve()
                if relative_path.is_absolute() or not is_inside(target, self.root):
                    self.fail("HASH-004", checksum, f"Target escapes repository at line {number}.")
                    continue
                if "artifacts" in checksum.parts and not is_inside(target, checksum.parent):
                    self.fail("HASH-005", checksum, f"Target escapes run at line {number}.")
                    continue
                if not target.is_file():
                    self.fail("HASH-006", checksum, f"Missing checksum target: {relative}.")
                elif file_hash(target) != digest.lower():
                    self.fail("HASH-007", checksum, f"Checksum mismatch: {relative}.")
                self.stats["checksum_entries"] += 1

    def check_runtime_evidence(self) -> None:
        specs = [
            ("v1", ("run_manifest.json", "manifest.json")),
            ("v2", ("run_manifest.json", "manifest.json")),
            ("comparisons", ("comparison_manifest.json",)),
        ]
        for version, names in specs:
            root = (
                self.root / "artifacts/comparisons"
                if version == "comparisons"
                else self.root / "artifacts/runs" / version
            )
            if not root.is_dir():
                continue
            passed = 0
            for directory in sorted(path for path in root.iterdir() if path.is_dir()):
                manifest_path = next(
                    (directory / name for name in names if (directory / name).is_file()),
                    None,
                )
                if directory.name.endswith("-failed"):
                    if manifest_path:
                        self.fail("EVID-001", manifest_path, "Failed run has success manifest.")
                    if (directory / "data/curated_tickets.csv").exists() or (directory / "warehouse").exists():
                        self.fail("EVID-002", directory, "Failed run published success data.")
                    continue
                if manifest_path is None:
                    self.fail("EVID-003", directory, "Run has no recognized success manifest.")
                    continue
                manifest = load_json(manifest_path)
                status = str(
                    manifest.get("overall_status", manifest.get("status", manifest.get("run_status", "")))
                ).upper()
                if status not in {"PASS", "SUCCESS", "COMPLETED"}:
                    self.fail("EVID-004", manifest_path, f"Run status is {status or 'MISSING'}.")
                else:
                    passed += 1
                if manifest.get("sample") is True:
                    self.fail("EVID-005", manifest_path, "Runtime evidence is labelled sample.")
                if version != "comparisons" and manifest.get("artifact_type") != "machine-generated-current-evidence":
                    self.fail("EVID-006", manifest_path, "Runtime artifact_type is missing.")
            if passed == 0 and self.require_runtime_evidence:
                self.fail("EVID-007", root, f"No successful {version} evidence run.")
            self.stats[f"{version}_successful_runs"] = passed

    def check_power_bi_pack(self) -> None:
        root = self.root / "V2_modernisation_analytics/bi"
        if not root.is_dir():
            return
        files = [path for path in root.rglob("*") if path.is_file()]
        requirements = {
            "DAX": any(path.suffix.lower() == ".dax" for path in files),
            "Power Query": any(path.suffix.lower() == ".m" for path in files),
            "theme JSON": any(path.suffix.lower() == ".json" and "theme" in path.name.lower() for path in files),
            "semantic model": any(path.name.lower() == "semantic-model.md" for path in files),
            "page catalogue": any(path.name.lower() == "pages.csv" for path in files),
            "visual catalogue": any(path.name.lower() == "visuals.csv" for path in files),
            "measure catalogue": any(path.name.lower() == "measures.csv" for path in files),
            "validation guidance": any(path.name.lower() == "refresh-and-test-guide.md" for path in files),
        }
        for label, present in requirements.items():
            if not present:
                self.fail("PBI-001", root, f"Portable build pack lacks {label}.")
        for path in files:
            if path.suffix.lower() == ".pbix":
                self.fail("PBI-002", path, "Unverified PBIX binary is not permitted.")
        self.stats["power_bi_files"] = len(files)

    def run(self) -> dict[str, Any]:
        checks = [
            self.check_layout, self.check_files_and_parsing, self.check_workflows,
            self.check_docs_and_mappings, self.check_rules, self.check_text_safety,
            self.check_samples, self.check_fixture_and_contracts,
            self.check_checksums, self.check_runtime_evidence,
            self.check_power_bi_pack,
        ]
        for check in checks:
            try:
                check()
            except Exception as exc:
                self.fail(
                    "VALIDATOR-001", self.root,
                    f"{check.__name__} crashed safely: {type(exc).__name__}: {exc}",
                )
        self.stats["check_groups"] = len(checks)
        ordered = sorted(self.findings, key=lambda item: (item.code, item.path, item.message))
        return {
            "schema_version": "1.0.0",
            "validation_mode": (
                "full" if self.require_runtime_evidence else "structure-only"
            ),
            "overall_status": "PASS" if not ordered else "FAIL",
            "repository_root": str(self.root),
            "statistics": dict(sorted(self.stats.items())),
            "finding_count": len(ordered),
            "findings": [asdict(item) for item in ordered],
        }


def write_report(path: Path, result: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8", newline="\n",
    )
    os.replace(temporary, path)


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(
        description="Fail-closed NOC Insight repository release validation."
    )
    value.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1],
        help="Repository root; defaults to the parent of tools.",
    )
    value.add_argument("--json", action="store_true", dest="json_only")
    value.add_argument("--report", type=Path)
    value.add_argument(
        "--structure-only",
        action="store_true",
        help=(
            "Permit an evidence-free checkout by skipping only EVID-007 runtime-"
            "evidence presence findings. Existing evidence is still validated."
        ),
    )
    value.add_argument(
        "--regenerating-release-evidence",
        action="store_true",
        help=(
            "Permit only release-verification log/index targets to be temporarily "
            "absent while the release verifier regenerates them."
        ),
    )
    return value


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"Repository integrity: FAIL\nRoot does not exist: {root}", file=sys.stderr)
        return 2
    result = Validator(
        root,
        require_runtime_evidence=not args.structure_only,
        allow_regenerating_release_evidence=args.regenerating_release_evidence,
    ).run()
    if args.report:
        write_report(args.report.resolve(), result)
    if args.json_only:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Repository integrity: {result['overall_status']}")
        print(f"Check groups: {result['statistics'].get('check_groups', 0)}")
        print(f"Candidate files: {result['statistics'].get('candidate_files', 0)}")
        print(f"Findings: {result['finding_count']}")
        for finding in result["findings"]:
            print(
                f"[{finding['code']}] {finding['path']}: {finding['message']}",
                file=sys.stderr,
            )
    return 0 if result["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
