# Dashboard guide

The executable dashboard is `dashboard/index.html` inside a successful V2 run. It uses the exact curated CSV and records curated/source hashes and run identity.

| Screen | Decision supported | Principal visuals |
|---|---|---|
| Executive Overview | size, closure, backlog, SLA and material flags | KPI cards, status and priority bars |
| Volume & Backlog | current lifecycle load and month pattern | status/month charts, P90 |
| Priority & Severity | urgency and governed impact | priority and severity-band charts |
| Region & Site | concentration and exposure | region/site charts, customer impact |
| Product & Root Cause | affected platform and cause | product/cause charts, downtime |
| SLA & Lifecycle | eligible performance and resolution distribution | SLA cards, duration bands, team chart |
| Risk & Critical | overlapping attention indicators | governed flag chart and definition table |
| Data Quality & V1-to-V2 Comparison | trust and migration evidence | run/DQ/source/comparison tables |

Navigation is keyboard-operable with ARIA tab roles. SVG charts contain titles/descriptions and do not rely on colour alone for their textual values. The layout responds to narrow screens and respects reduced-motion preference.

The HTML has no external font/script/CDN dependency. It is not Power BI and does not provide RLS, scheduled refresh, drill-through persistence or production alerting. Filters are represented as governed grouped views; add interactive cross-filtering only with equivalent tests and accessible state announcements.
