# V1 baseline capture process

1. Declare one canonical synthetic source contract and cohort in `shared/`.
2. Freeze the six V1 fields and the one-row-per-ticket grain.
3. Validate required fields, category domains, numeric constraints, and ticket
   uniqueness before writing a database.
4. Create a new SQLite database from the versioned schema.
5. Execute each versioned report SQL file independently.
6. Compare exports byte-for-byte with reviewed expected results.
7. Record source, baseline, SQL, output, and log hashes under one `v1_run_id`.
8. Let the independent comparison layer read completed V1 and V2 evidence.

The baseline scripts refuse to overwrite databases, non-empty export folders,
or immutable run directories. Verification mode uses a disposable temporary
directory and leaves the repository unchanged.

