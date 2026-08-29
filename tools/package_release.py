#!/usr/bin/env python3
"""Create and inspect the portable repository ZIP without hidden cache material."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from typing import Iterable, Sequence
import zipfile


FORBIDDEN_PARTS = {
    ".git", ".idea", ".pytest_cache", ".ruff_cache", ".venv", "node_modules",
    "__pycache__", ".spreadsheet_work", "build", "dist",
}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".tmp", ".swp", ".zip"}
REQUIRED_PATHS = {
    "README.md",
    "EVIDENCE_INDEX.md",
    "LICENSE",
    "AUTHENTICITY.md",
    "DATA_PROVENANCE.md",
    "V1_operational_baseline/README.md",
    "V2_modernisation_analytics/README.md",
    "comparison/README.md",
    "logs/README.md",
    "logs/LOG_INDEX.csv",
    "docs/diagrams/gallery.md",
    "docs/diagrams/render_manifest.csv",
    "V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md",
    "V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv",
    "artifacts/release/NOC_Insight_Analytical_Evidence_Workbook.xlsx",
    "artifacts/release/dashboard/index.html",
    "artifacts/release/dashboard/dashboard_data.json",
    "artifacts/release/dashboard/dashboard_manifest.json",
    "artifacts/release/screenshot_manifest.json",
    "artifacts/release/verification/verification_summary.json",
    "artifacts/release/repository_manifest.csv",
    "artifacts/release/repository_manifest.json",
    "artifacts/release/SBOM.cdx.json",
    "artifacts/release/release_summary.json",
    "artifacts/release/SHA256SUMS",
    "artifacts/validation/repository_integrity.json",
}


def sha256_file(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def is_forbidden(relative: Path) -> bool:
    return (
        any(part in FORBIDDEN_PARTS for part in relative.parts)
        or any(part.endswith(".egg-info") for part in relative.parts)
        or relative.suffix.lower() in FORBIDDEN_SUFFIXES
    )


def release_files(root: Path, output: Path, checksum: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        resolved = path.resolve()
        if resolved in {output.resolve(), checksum.resolve()}:
            continue
        relative = path.relative_to(root)
        if not is_forbidden(relative):
            yield path


def sole_evidence_directory(root: Path, relative: str, label: str) -> Path:
    parent = root / relative
    directories = sorted(path for path in parent.iterdir() if path.is_dir())
    if len(directories) != 1:
        raise ValueError(
            f"Expected exactly one authoritative {label} directory beneath {relative}; "
            f"observed {len(directories)}"
        )
    return directories[0]


def verify_sha256sums(checksum_file: Path) -> int:
    errors: list[str] = []
    declared: set[str] = set()
    base = checksum_file.parent.resolve()
    for number, line in enumerate(checksum_file.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        if not match:
            errors.append(f"Malformed checksum line {number}")
            continue
        expected, relative = match.groups()
        if relative in declared:
            errors.append(f"Duplicate checksum target: {relative}")
            continue
        declared.add(relative)
        target = (base / relative).resolve()
        try:
            target.relative_to(base)
        except ValueError:
            errors.append(f"Checksum target escapes its evidence root: {relative}")
            continue
        if not target.is_file():
            errors.append(f"Checksum target is missing: {relative}")
        elif sha256_file(target) != expected.lower():
            errors.append(f"Checksum mismatch: {relative}")
    if errors:
        raise ValueError("; ".join(errors))
    return len(declared)


def validate_source_tree(root: Path) -> tuple[list[Path], dict[str, str], int]:
    missing = sorted(relative for relative in REQUIRED_PATHS if not (root / relative).is_file())
    if missing:
        raise FileNotFoundError("Required release files are missing: " + ", ".join(missing))

    identities = {
        "v1_run_id": sole_evidence_directory(root, "artifacts/runs/v1", "V1").name,
        "v2_run_id": sole_evidence_directory(root, "artifacts/runs/v2", "V2").name,
        "comparison_id": sole_evidence_directory(root, "artifacts/comparisons", "comparison").name,
    }
    release_summary = json.loads(
        (root / "artifacts/release/release_summary.json").read_text(encoding="utf-8-sig")
    )
    if release_summary.get("overall_status") != "PASS":
        raise ValueError("Release summary is not PASS")
    for key, value in identities.items():
        if release_summary.get("release_identity", {}).get(key) != value:
            raise ValueError(f"Release summary {key} does not match the sole evidence directory")

    verification = json.loads(
        (root / "artifacts/release/verification/verification_summary.json").read_text(
            encoding="utf-8-sig"
        )
    )
    if verification.get("overall_status") != "PASS":
        raise ValueError("Release verification is not PASS")
    if verification.get("checks_failed") != 0:
        raise ValueError("Release verification records failed checks")

    portable_evidence = [
        root / "artifacts/release/verification/verification_summary.json",
        root / "artifacts/validation/repository_integrity.json",
        *sorted((root / "artifacts/release/verification").glob("*.log")),
    ]
    user_segment = "Users"
    home_segment = "home"
    personal_path = re.compile(
        r"(?:[A-Za-z]:[\\\\/]" + user_segment + r"[\\\\/]|/" + user_segment
        + r"/|/" + home_segment + r"/)",
        re.IGNORECASE,
    )
    leaks = []
    for path in portable_evidence:
        if path.is_file() and personal_path.search(path.read_text(encoding="utf-8-sig", errors="replace")):
            leaks.append(path.relative_to(root).as_posix())
    if leaks:
        raise ValueError("Published evidence contains personal absolute paths: " + ", ".join(leaks))

    checksum_entries = 0
    checksum_files = [
        root / "artifacts/release/SHA256SUMS",
        root / "artifacts/runs/v1" / identities["v1_run_id"] / "SHA256SUMS",
        root / "artifacts/runs/v2" / identities["v2_run_id"] / "SHA256SUMS",
        root / "artifacts/comparisons" / identities["comparison_id"] / "SHA256SUMS",
    ]
    for checksum_file in checksum_files:
        checksum_entries += verify_sha256sums(checksum_file)

    files = sorted(release_files(root, Path("__outside__"), Path("__outside__.sha256")))
    if not files:
        raise ValueError("Repository contains no release files")
    forbidden = [path.relative_to(root).as_posix() for path in root.rglob("*") if is_forbidden(path.relative_to(root))]
    if forbidden:
        raise ValueError(
            "Forbidden cache/build material remains in the source tree: " + ", ".join(sorted(forbidden)[:20])
        )
    zero_byte = [
        path.relative_to(root).as_posix()
        for path in files
        if path.stat().st_size == 0 and path.name != ".gitkeep"
    ]
    if zero_byte:
        raise ValueError("Unexpected zero-byte files: " + ", ".join(zero_byte))
    return files, identities, checksum_entries


def write_zip(root: Path, output: Path, root_folder: str, files: Sequence[Path]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + ".tmp")
    if temporary.exists():
        temporary.unlink()
    with zipfile.ZipFile(
        temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, strict_timestamps=False
    ) as archive:
        for path in files:
            relative = path.relative_to(root).as_posix()
            archive.write(path, f"{root_folder}/{relative}")
    temporary.replace(output)


def inspect_zip(output: Path, root_folder: str, expected_files: Sequence[Path], root: Path) -> None:
    with zipfile.ZipFile(output, "r") as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP CRC verification failed at {bad}")
        names = archive.namelist()
        prefix = root_folder.rstrip("/") + "/"
        if not names or any(not name.startswith(prefix) for name in names):
            raise ValueError("ZIP does not contain exactly one requested root folder")
        if len(names) != len(expected_files) or len(names) != len(set(names)):
            raise ValueError("ZIP entry count does not match the source manifest or contains duplicates")
        forbidden = [
            name for name in names
            if is_forbidden(Path(name).relative_to(root_folder))
        ]
        if forbidden:
            raise ValueError("ZIP contains forbidden cache/build paths")
        expected = {f"{prefix}{path.relative_to(root).as_posix()}" for path in expected_files}
        if set(names) != expected:
            raise ValueError("ZIP entries differ from the selected repository files")


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    value.add_argument("--output", type=Path)
    value.add_argument("--root-folder")
    return value


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = args.root.resolve()
    output = (args.output or root.with_suffix(".zip")).resolve()
    checksum = output.with_suffix(output.suffix + ".sha256")
    root_folder = args.root_folder or root.name
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,127}", root_folder):
        print("FAIL: root folder is not a safe portable name", file=sys.stderr)
        return 2
    if output == root or root in output.parents:
        print("FAIL: ZIP output must be outside the repository tree", file=sys.stderr)
        return 2
    try:
        files, identities, checksum_entries = validate_source_tree(root)
        write_zip(root, output, root_folder, files)
        inspect_zip(output, root_folder, files, root)
        digest = sha256_file(output)
        checksum.write_text(f"{digest}  {output.name}\n", encoding="utf-8", newline="\n")
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    result = {
        "overall_status": "PASS",
        "zip_path": str(output),
        "zip_sha256": digest,
        "zip_bytes": output.stat().st_size,
        "entry_count": len(files),
        "root_folder": root_folder,
        "checksum_entries_verified_before_packaging": checksum_entries,
        **identities,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
