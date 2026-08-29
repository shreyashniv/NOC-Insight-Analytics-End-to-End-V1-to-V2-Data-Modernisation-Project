# Executable validation rules

`config/data_quality.yaml` is the V2 catalogue. The pipeline compares its configured IDs with the IDs actually emitted; a mismatch fails the run. Cross-version `PAR-001`–`PAR-010` rules belong to the independent root `comparison/` package, not to V2 DQ.

| Rule | Severity | Executable assertion |
|---|---|---|
| `ING-001` | BLOCKER | source exists, is non-empty and parses completely |
| `ING-002` | BLOCKER | manifest records SHA-256, schema, row and column counts |
| `CON-001` | BLOCKER | non-empty required-field contract is loaded |
| `CON-002` | BLOCKER | no unversioned unexpected source columns |
| `KEY-001` | BLOCKER | `ticket_id` populated |
| `KEY-002` | BLOCKER | `ticket_id` unique at ticket grain |
| `DOM-001` | BLOCKER | governed values stay inside approved domains |
| `DOM-002` | BLOCKER | Boolean fields are typed Booleans |
| `NUM-001` | BLOCKER | numeric values remain inside contract bounds |
| `TIME-001` | BLOCKER | UTC timestamps parse and resolved is not before opened |
| `TIME-003` | HIGH | terminal status and resolution timestamp agree |
| `DER-001` | HIGH | severity, flags and SLA value recompute exactly |
| `LIN-001` | BLOCKER | source = accepted + rejected |
| `TRN-001` | BLOCKER | no typed transformation rejection in reference release |
| `PRIV-001` | BLOCKER | curated values contain no credential-like pattern |
| `REF-001` | BLOCKER | zero warehouse foreign-key violations |
| `REC-001` | BLOCKER | curated count = fact count = distinct ticket IDs |

Every result includes rule/version/dataset/severity/expected/observed/status/failure count/safe sample IDs/duration. No full source row or credential is copied to logs.

BLOCKER fails and withholds publication. HIGH also fails in this release; no implicit exception path exists. MEDIUM/LOW are reserved for future quantified warnings. A conditional control must report not applicable in its owning system rather than being counted as a pass.
