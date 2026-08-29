# Release register

The register records actual releases only. Draft targets remain `PLANNED` and are not evidence that a release occurred.

| Release | Date | Commit | Status | V1 version | V2 version | Source checksum | Comparison ID | Power BI status | Evidence index | Approver | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0.0-reviewed-source | 2026-08-18 | `1b5643fa72e34bde75faa17321728bc232551824` | HISTORICAL_SOURCE_EVIDENCE | Declared source boundary | Reviewed source boundary | See audit record | NOT_APPLICABLE | Genuine historical PBIX existed in reviewed source; not copied as reconstructed proof | External audit report | Mentor review | Origin marker only; placeholder claims were not accepted |
| 0.1.0 | TBD | TBD | PLANNED | `1.0.0-declared-reconstructed` | `noc-ticket-curated-v2` 2.0.0 | TBD | TBD | `STATIC_BUILD_SPECIFICATION` | TBD | TBD | First reconstructed release only after all non-BI required gates pass |

## Release evidence checklist

- exact tag and commit;
- supported Python/platform information and resolved dependencies;
- repository-integrity, V1, V2, comparison, mapping, security, and syntax results;
- source, V1, V2, and comparison manifests/checksums;
- current limitations and open high-impact risks;
- licence/provenance/attribution review;
- change and migration notes;
- Power BI status and evidence if applicable; and
- approver identity and UTC approval time.

Do not fill `TBD` with invented values. CI may prepare a release candidate bundle, but a human approves the release record after reviewing current evidence.
