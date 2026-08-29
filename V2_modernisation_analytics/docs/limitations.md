# Limitations and non-claims

- Data is newly generated synthetic training data; no real NOC performance inference is valid.
- V1 is declared/reconstructed, not proven historical production operation.
- Thirty-two rows exercise correctness, not scale, seasonality or statistical representativeness.
- Severity/impact/risk thresholds are transparent training assumptions, not validated business policy or ML.
- SLA ignores pauses, business calendars, entitlement history and effective-dated policies.
- Current snapshots are generated per run, not retained daily history.
- Opened/resolved events are derived from ticket fields, not a complete event stream.
- SQLite/CSV/in-memory processing is portable but not a proposed high-volume enterprise platform.
- The local dashboard server is read-only and has no watcher, auto-rebuild or automatic data refresh. A changed CSV has no effect until an explicit dashboard build is run.
- External scheduler, API, secrets, database, alert delivery and observability backend are absent by design.
- No PBIX or Power BI Service refresh evidence is claimed; only a build pack is supplied.
- No RLS is implemented because the fixture is synthetic/public; production access needs a separate threat/access model.
- Root cause for unresolved tickets may be Unknown; it must not be guessed.
- The original audited 50,000-row data/notebook/PBIX are not redistributed and their historical metrics are not current evidence.

These boundaries are deliberate trust controls. A feature becomes implemented only after its contract, owner, code, negative tests and current run evidence exist.
