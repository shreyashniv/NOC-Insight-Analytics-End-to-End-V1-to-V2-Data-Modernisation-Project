# V1 runtime

The baseline is intentionally portable and uses only Python's standard library
(`csv`, `decimal`, `hashlib`, `json`, `sqlite3`, and `unittest`).

- Supported Python: 3.11 and 3.12
- Database: embedded SQLite supplied by Python
- Time zone for run evidence: UTC
- Text encoding: UTF-8
- CSV line ending on generated evidence: platform independent through Python's
  CSV writer; hashes are always computed from the actual bytes

`requirements.lock` records that there is no third-party runtime dependency.
The repository-level development environment may add a pinned test runner, but
the V1 evidence path does not depend on it.

