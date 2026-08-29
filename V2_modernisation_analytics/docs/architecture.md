# V2 architecture

## Design objective

V2 is a portable reference implementation of a governed analytics boundary, not a simulated enterprise platform. It proves the parts that can be proven on a deterministic synthetic ticket snapshot: explicit contracts, typed transformation, fail-closed quality, atomic file publication, transactional warehouse loading, independent reconciliation, accessible analytics and traceable evidence.

## Component boundaries

Unless otherwise stated, Python module paths in the table are relative to `V2_modernisation_analytics/src/noc_insight/`. The root `comparison/` path is deliberately outside V2.

| Boundary | Responsibility | Must not do |
|---|---|---|
| `V2_modernisation_analytics/config/` | version source/curated contracts, DQ catalogue and logging policy | contain secrets or machine-specific paths |
| `etl/extract.py` | read immutable CSV, verify header/population and create source manifest | mutate the source or silently drop columns |
| `etl/transform.py` | pure typed transformation and row-level rejection reasons | write files, connect externally or duplicate KPI code |
| `etl/validate.py` | execute dataset rules and return structured rule results | report unconditional PASS or publish data |
| `etl/load.py` | atomic CSV/JSON evidence writes | publish before quality passes |
| `warehouse/` | hash-guarded migrations, transactional replacement and reconciliation | use uncontrolled schema changes or append duplicate snapshots |
| `metrics.py` | one governed KPI calculation implementation for Python/dashboard | change source or warehouse state |
| `dashboard.py` | render current evidence into portable HTML/JSON | claim Power BI, production refresh or live telemetry |
| `etl/pipeline.py` | orchestrate stages, failure withholding, run identity and checksums | overwrite an existing run or hide exceptions |
| `comparison/` at root | independently compare V1/V2 exports | import V2 business-rule functions |

## Publication transaction

Each run writes into a unique hidden temporary directory. Source evidence, quarantine and DQ results are created first. Curated data is written only when blocker/high rules pass. Warehouse tables are loaded inside an immediate SQLite transaction and then reconciled. Dashboard and manifests are generated only after the warehouse gate. The complete temporary directory is atomically renamed to the immutable run ID. Any exception creates a `-failed` evidence directory; it never becomes a successful publication.

## Security and portability

The executable core is Python 3.11+ standard library only. SQLite is used deliberately so a reviewer can reproduce the warehouse without a server or credential. The project never falls back to a shared localhost database. External database support would require an explicit connector, least-privilege account, secret manager, network policy, integration tests and a separately approved deployment profile.

## Scalability boundary

The fixture has 32 records and is intended for correctness and reviewability. CSV materialisation, in-memory transformation and full-snapshot SQLite replacement are not presented as a high-volume design. Before scale-out, profile realistic volume, define incremental watermarks and deletion behaviour, add partitioning and query benchmarks, and prove the same contracts and parity rules on the selected platform.
