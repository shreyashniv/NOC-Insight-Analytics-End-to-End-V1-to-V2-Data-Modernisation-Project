# Shared canonical comparison data

This directory is the single source of truth for the bounded data cohort used to
reproduce V1, exercise V2, and prove V1-to-V2 comparability.

## What is committed

- `data/contracts/tickets_source.schema.json` defines the CSV row contract.
- `data/sample/canonical_ticket_snapshot.csv` is a small, deterministic,
  synthetic training fixture. It contains no production or personal data.
- `data/sample/SHA256SUMS` binds the fixture and contract to exact bytes.
- `scripts/generate_canonical_fixture.py` holds the reviewed deterministic
  synthetic definition and binds it to both the contract hash and fixture hash.

V1 deliberately consumes only the six fields declared in its baseline scope:
`ticket_id`, `region`, `product_area`, `priority`, `downtime_minutes`, and
`customers_affected`. V2 uses the additional genuine lifecycle, SLA, site,
channel, cause, impact, and source fields and derives governed analytical
classifications. It must not change the shared six-field meaning silently.

CSV blanks represent JSON `null` only where the contract explicitly permits
nulls (`resolved_at_utc`, `resolution_minutes`, and an unresolved
`root_cause`). All timestamps are UTC and all records are explicitly synthetic.

## Integrity check

From the repository root:

```powershell
python shared/scripts/generate_canonical_fixture.py --verify
python shared/tests/test_source_contract.py
```

To create a byte-identical copy at a new path:

```powershell
python shared/scripts/generate_canonical_fixture.py --output local/canonical_ticket_snapshot.csv
```

The generator refuses to overwrite an existing file. Its `--verify` mode checks
the 23-field contract order, synthetic-data classification, exact 32-row LF
serialization, contract SHA-256, and fixture SHA-256 without writing.

The fixture is intentionally small enough to review in Git. Larger local or
restricted datasets must stay outside the repository and be selected through a
documented, repository-relative configuration. Never replace this fixture with
real customer, employee, device, or credential data.
