"""Configuration and deterministic hashing helpers."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import tomllib
from typing import Any


@dataclass(frozen=True)
class Settings:
    source_path: Path
    project_root: Path
    project_name: str
    version: str
    environment: str
    synthetic_data_only: bool
    fail_on_rejected_rows: bool
    publish_curated: bool
    build_warehouse: bool
    build_dashboard: bool
    rules_file: Path
    contract_file: Path
    warehouse_database_name: str
    dashboard_title: str
    auto_refresh_seconds: int
    log_level: str


def load_json_yaml(path: str | Path) -> dict[str, Any]:
    """Load the repository's JSON-compatible YAML files without a dependency."""

    source = Path(path).resolve()
    try:
        value = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to load JSON-compatible YAML: {source}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Configuration root must be an object: {source}")
    return value


def load_settings(path: str | Path) -> Settings:
    source = Path(path).resolve()
    try:
        raw = tomllib.loads(source.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"Unable to load settings: {source}: {exc}") from exc

    project_root = source.parent.parent
    project = raw.get("project", {})
    pipeline = raw.get("pipeline", {})
    quality = raw.get("quality", {})
    warehouse = raw.get("warehouse", {})
    dashboard = raw.get("dashboard", {})
    logging = raw.get("logging", {})

    def resolve(relative: str) -> Path:
        return (project_root / relative).resolve()

    settings = Settings(
        source_path=source,
        project_root=project_root,
        project_name=str(project.get("name", "NOC Insight Analytics")),
        version=str(project.get("version", "2.0.0")),
        environment=str(project.get("environment", "local-reference")),
        synthetic_data_only=bool(project.get("synthetic_data_only", True)),
        fail_on_rejected_rows=bool(pipeline.get("fail_on_rejected_rows", True)),
        publish_curated=bool(pipeline.get("publish_curated", True)),
        build_warehouse=bool(pipeline.get("build_warehouse", True)),
        build_dashboard=bool(pipeline.get("build_dashboard", True)),
        rules_file=resolve(str(quality.get("rules_file", "config/data_quality.yaml"))),
        contract_file=resolve(str(quality.get("contract_file", "config/curated_ticket_contract.yaml"))),
        warehouse_database_name=str(warehouse.get("database_name", "noc_insight_warehouse.sqlite")),
        dashboard_title=str(dashboard.get("title", "NOC Insight Analytics")),
        auto_refresh_seconds=max(0, int(dashboard.get("auto_refresh_seconds", 60))),
        log_level=str(logging.get("level", "INFO")).upper(),
    )
    for required in (settings.rules_file, settings.contract_file):
        if not required.is_file():
            raise ValueError(f"Configured file does not exist: {required}")
    return settings


def sha256_file(path: str | Path) -> str:
    digest = sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def stable_json_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return sha256(payload.encode("utf-8")).hexdigest()

