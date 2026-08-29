# Semantic model specification

## Model status

`STATIC_BUILD_SPECIFICATION`; relationships become runtime evidence only inside a built and inspected PBIX.

## Tables

| Table | Grain | Load | Key | Purpose |
|---|---|---:|---|---|
| `Fact Ticket` | One row per `ticket_id` | Yes | `ticket_id` | Numeric facts, timestamps, Boolean rules, governed resolution/severity bands, run lineage, and foreign keys |
| `Dim Date` | One row per synthetic opened date | Yes | `date_key` | Opened date/month/weekday grouping only |
| `Dim Region` | One row per region | Yes | `region_key` | Region labels |
| `Dim Site` | One row per site | Yes | `site_key` | Ticket-site grouping; not device telemetry |
| `Dim Product Area` | One row per product area | Yes | `product_area_key` | Product analysis |
| `Dim Priority` | One row per priority | Yes | `priority_key` | P1–P4 ordering |
| `Dim Status` | One row per current status | Yes | `status_key` | Current-snapshot state |
| `Dim Category` | One row per category | Yes | `category_key` | Synthetic category grouping |
| `Dim Root Cause` | One row per source root-cause label | Yes | `root_cause_key` | Source-labelled cause grouping; no independent causal proof |
| `Dim Owning Team` | One row per team | Yes | `owning_team_key` | Synthetic assignment grouping |
| `Run Manifest` | Attribute/value rows for one V2 run | Yes | `attribute` | Display source/run truth and limitations; no relationship to facts |
| `Data Quality Results` | One row per executed V2 DQ rule | Yes | `rule_id` | Machine-generated rule status, severity, failure count, and duration |
| `Stg Tickets` | Exact curated CSV | No | `ticket_id` | Typed checked query used to construct model tables |

## Relationships

Create active single-direction one-to-many relationships from each dimension key to the corresponding `Fact Ticket` key. Do not use bidirectional filtering. `Run Manifest` remains disconnected and is used only by explicit evidence measures or a single-row evidence visual.

`Dim Date[date_key]` filters `Fact Ticket[date_key]`. The fact date key is populated by joining `Fact Ticket[opened_date]` to `Dim Date[opened_date]`. `Dim Site[site_key]` filters `Fact Ticket[site_key]`; the fact key lookup joins on both `site` and `region` because the dimension grain is the site/region pair. `Dim Root Cause[root_cause_key]` filters `Fact Ticket[root_cause_key]`; null or blank source labels are normalised to `Unconfirmed` on both sides before the key join. There is no resolved-date role-playing relationship in this release; adding one requires explicit inactive relationship/measure design and tests.

## Sort and display

- `Dim Priority[priority]` sorts by `priority_sort` (`P1=1` through `P4=4`).
- Status sorts `Open`, `In Progress`, `Resolved`, `Closed` through an explicit sort field.
- Month labels sort by a true date/month key, never alphabetically.
- `Fact Ticket[Resolution Band]` sorts by `Fact Ticket[Resolution Band Sort]`: `Under 4h` (`0 <= hours < 4`) = 1, `4 to <12h` (`4 <= hours < 12`) = 2, `12 to <24h` (`12 <= hours < 24`) = 3, `24h+` (`hours >= 24`) = 4, and `Open / unresolved` (blank duration) = 5. These labels and boundaries match the executable HTML dashboard; a negative duration fails refresh.
- `Fact Ticket[Severity Band]` sorts by `Fact Ticket[Severity Band Sort]`: `Low (0-34)` (`0 <= severity < 35`) = 1, `Medium (35-64)` (`35 <= severity < 65`) = 2, `High (65-79)` (`65 <= severity < 80`) = 3, and `Critical (80-100)` (`80 <= severity <= 100`) = 4. These labels and boundaries match the executable HTML dashboard; a blank or out-of-range severity fails refresh.
- Hide surrogate keys, source row number, transformation version, and raw Boolean columns from report view unless required for the methodology page.
- Use display folders: `Population`, `Impact`, `Resolution and SLA`, `Risk`, and `Evidence`.

## Measure policy

Use only explicit measures from `dax/measures.dax`. Disable implicit measures. Counts use `DISTINCTCOUNT(ticket_id)` and all rates use `DIVIDE` with blank on an empty denominator. DAX results must reconcile to the V2 metrics JSON and independent reference outputs within `measures.csv` tolerance.

## Filter contract

Current slicers: opened month/date, region, site, product area, priority, status, category, root cause, owning team, customer tier, and source channel. Pages must show filter context and provide reset navigation. No hidden page filter may change a headline KPI without being documented in `visuals.csv`.

## Security boundary

The fixture is synthetic and contains no personal identity. Row-level security is `NOT_APPLICABLE` for the local portfolio release. Do not add decorative RLS roles. A real deployment needs an access model, identity/group mapping, denial tests, and owner approval.

## Unsupported model claims

There is no ordered event fact, daily ticket snapshot, device/network telemetry fact, production date freshness service, or alert-delivery fact. Those remain `BLOCKED_MISSING_DATA` or `DEFERRED` and must not be created by duplicating current ticket rows.
