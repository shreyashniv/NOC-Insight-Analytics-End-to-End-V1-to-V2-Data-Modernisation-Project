# Repository integrity validator

This dependency-free release gate fails closed. A missing proof, malformed file,
checksum mismatch, unsafe workflow, contract inconsistency, unlabelled sample,
or internal validator error returns a non-zero exit code.

Run from the repository root:

    python tools/validate_repository.py

Machine-readable output and a retained report are also available:

    python tools/validate_repository.py --json
    python tools/validate_repository.py --report artifacts/validation/repository_integrity.json

For a fresh clone, before runtime evidence has been generated, use:

    python tools/validate_repository.py --structure-only

`--structure-only` skips only the three `EVID-007` presence requirements for a
successful V1 run, V2 run and comparison. It does not skip any structural,
contract, workflow, documentation, checksum or Power BI checks, and it still
validates every runtime-evidence package that is present. It is therefore a
pre-execution CI gate, not a release sign-off. The default command remains the
full fail-closed validation and requires all three successful evidence types.

The validator checks authoritative boundaries; zero-byte files; structured
formats; the five unmasked workflows; 11 Mermaid diagrams; mapping headers and
status vocabulary; independent PAR-001 through PAR-010 declarations; possible
credentials and personal paths without printing values; deterministic synthetic
fixture schema, row count and key; source/curated contracts; run manifests;
failed-publication boundaries; checksums; and the portable Power BI build pack.

This is a release-integrity gate, not a security certification or a substitute
for human analytical review. Binary dependencies and third-party services need
their own approved scanning and operational validation.
