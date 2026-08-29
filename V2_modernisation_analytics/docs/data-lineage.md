# Data lineage and evidence chain

## Authoritative route

1. `shared/data/sample/canonical_ticket_snapshot.csv` is the only committed active source fixture.
2. `shared/data/contracts/tickets_source.schema.json` defines its 23 fields and synthetic classification.
3. The extractor verifies the V2 source contract, calculates SHA-256, counts rows/columns and intentionally omits the machine path from portable evidence.
4. Transformation maps each source row to exactly one accepted curated row or one quarantined rejection. `source_row_number` and `v2_run_id` preserve traceability.
5. DQ proves keys, domains, numeric bounds, chronology, terminal completeness, formula parity, population reconciliation and credential-like-value screening.
6. The curated CSV is published atomically only after DQ passes.
7. Versioned SQL migrations build the bounded warehouse; one transaction replaces current snapshot facts and validates foreign keys, counts and unique keys.
8. Metrics and dashboard consume the accepted curated output. They do not reread the raw source or implement a second transformation.
9. The independent comparator reads V1/V2 exported rows and manifests, verifies source identity and recalculates shared KPIs.
10. Run and comparison packages record checksums so later edits are detectable.

## Row bridge

The non-negotiable equation is:

```text
source_rows = accepted_rows + rejected_rows
```

The bundled release expects `32 = 32 + 0`. A malformed record changes the right side and blocks successful publication because `TRN-001` is a blocker in this reference profile.

## Version identities

| Identity | Location | Purpose |
|---|---|---|
| source SHA-256 | source/V1/V2/comparison manifests | proves cohort equality |
| contract/rules hashes | V2 run manifest | proves configuration used |
| transformation version | every curated row | identifies business-rule boundary |
| V1 run ID | V1 manifest/comparison | binds baseline SQL and exports |
| V2 run ID | every curated/warehouse/event/snapshot row | binds publication |
| comparison ID | comparison package and release dashboard | binds parity decision |

## Data-basis substitution

The audited project’s original 50,000-row files and PBIX are not copied here because creator, licence and redistribution rights were unresolved. This repository therefore uses newly created synthetic data and generates new metrics. Historical audit numbers are not presented as current-run evidence. The substitution is documented as a migration decision, not hidden as routine cleaning.
