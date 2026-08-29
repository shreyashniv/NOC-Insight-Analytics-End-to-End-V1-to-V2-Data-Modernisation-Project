# V1 limitations

1. This is a declared/reconstructed reference, not proof of a historical
   production system or its former operating performance.
2. The committed 32-row cohort is deterministic synthetic training data. Its
   balanced category counts are useful for regression tests, not market claims.
3. V1 projects only six source fields and intentionally discards lifecycle, SLA,
   channel, cause, customer, security, and data-loss context.
4. SQLite is used for reproducibility; it does not demonstrate enterprise
   scaling, access control, backup, concurrency, or disaster recovery.
5. Counts describe the selected snapshot only. No date trend is inferred from
   the `day_of_week` idea in the earlier analysis.
6. `downtime_minutes` is a ticket attribute and must not be treated as outage
   duration across deduplicated network events.
7. `product_area` is not a service identifier.
8. Expected results are valid only for the exact source and SQL hashes recorded
   in `BASELINE_MANIFEST.json`.

