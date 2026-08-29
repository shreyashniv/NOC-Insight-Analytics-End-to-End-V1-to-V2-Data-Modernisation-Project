# Architecture and evidence diagrams

This is the authoritative Mermaid source for eleven portfolio diagrams. Each
diagram answers a specific reviewer question and uses the same status language
as the repository contracts.

| Visual state | Meaning |
|---|---|
| **Current · implemented** | Executable in this repository against the governed synthetic fixture |
| **Independently verified** | Recalculated or gated by a separate comparison or validation boundary |
| **Static specification** | Build-ready design material, but not an implemented binary |
| **Planned / deferred** | A deliberate next-stage capability with prerequisites |
| **Blocked — missing data** | Cannot be claimed until a governed source exists |
| **Failure / withheld** | A fail-closed path that prevents success publication |

The diagrams are documentation evidence, not runtime proof. Historical
50,000-row audit figures are context only; the current executable basis is the
32-row synthetic fixture governed by `ADR-002`. Start with the
[rendered gallery](gallery.md) for portable PNG/SVG views, and use
[render_manifest.csv](render_manifest.csv) for source and render hashes.

## Coverage map

| ID | Diagram | Reviewer question | Primary state |
|---|---|---|---|
| DIA-01 | Current implemented repository | What really runs today? | Current + independently verified |
| DIA-02 | Target production architecture | What is current, planned, or blocked? | Mixed status roadmap |
| DIA-03 | V1/V2 comparison sequence | How is alignment proved without self-confirmation? | Current + independently verified |
| DIA-04 | Current bounded warehouse ERD | What data model is actually populated? | Current implemented |
| DIA-05 | Future history and telemetry ERD | Which analytical grains are still unavailable? | Planned + blocked |
| DIA-06 | Fail-closed DQ and alignment | Where can publication stop? | Current + independently verified |
| DIA-07 | CI and release gates | Which automated gates protect a change? | Current implemented |
| DIA-08 | Dashboard navigation | Which screens exist, and which do not? | Current + planned/blocked |
| DIA-09 | Run/comparison lifecycle | How does evidence move from input to immutable package? | Current + verified |
| DIA-10 | Power BI build/evidence path | What exists before a genuine PBIX is claimed? | Static specification + planned |
| DIA-11 | Data-contract change control | How is analytical meaning changed safely? | Current documented control |

## 1. Current implemented repository

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":34,"rankSpacing":44}}}%%
flowchart TB
  SRC["CURRENT · governed source<br/>32 deterministic synthetic tickets"] --> CONTRACT["CURRENT · identity contract<br/>23 fields · JSON Schema · SHA-256"]

  subgraph BASELINE["V1 · declared/reconstructed baseline"]
    direction TB
    V1LOAD["Six-field projection"] --> V1SQL["SQLite reference queries"] --> V1PROOF["Regression results<br/>manifest + checksums"]
  end

  subgraph MODERN["V2 · executable modernisation"]
    direction TB
    EXTRACT["Contract-aware extract"] --> TRANSFORM["36-field transform<br/>rule version 2.0.0"] --> DQ{"Fail-closed DQ"}
    DQ -->|Pass| V2PROOF["Curated CSV + warehouse<br/>manifest + checksums"]
    DQ -->|Blocker/high fail| WITHHELD["Quarantine + failed manifest<br/>success outputs withheld"]
    V2PROOF --> HTML["Eight-screen local<br/>static HTML dashboard"]
  end

  subgraph INDEPENDENT["Independent verification boundary"]
    direction LR
    MAP["Five mappings<br/>parity + approval policy"] --> GATE["PAR-001–PAR-010<br/>independent recalculation"] --> CMP["Checksummed comparison package"]
  end

  CONTRACT --> V1LOAD
  CONTRACT --> EXTRACT
  V1PROOF --> GATE
  V2PROOF --> GATE
  CONTRACT --> GATE

  classDef source fill:#F1F5F9,stroke:#475569,stroke-width:2px,color:#172033;
  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef verified fill:#DBEAFE,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A;
  classDef failure fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class SRC,CONTRACT,MAP source;
  class V1LOAD,V1SQL,V1PROOF,EXTRACT,TRANSFORM,DQ,V2PROOF,HTML implemented;
  class GATE,CMP verified;
  class WITHHELD failure;
```

**Read it as:** one governed source feeds two explicit version boundaries; the
comparison reads serialised evidence rather than importing V2 transformation
logic. The red path is a safety control, not a missing capability.

## 2. Target production architecture — deferred expansion

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":32,"rankSpacing":44}}}%%
flowchart LR
  subgraph TODAY["CURRENT · verified synthetic batch reference"]
    direction TB
    CSV["Governed CSV snapshot"] --> PIPE["Batch ETL + DQ"] --> STORE[("Curated CSV + SQLite")]
    STORE --> DASH["Local static HTML dashboard"]
    STORE --> SPEC["Power BI<br/>static build specification"]
  end

  subgraph INPUTS["SOURCE PREREQUISITES"]
    direction TB
    API["PLANNED · approved<br/>production ticket API"]
    EVENTS["BLOCKED · governed ordered<br/>status-event history absent"]
    TELEMETRY["BLOCKED · device/network<br/>telemetry absent"]
  end

  subgraph TARGET["PLANNED · production platform, not implemented here"]
    direction TB
    INGEST["Authenticated ingestion<br/>schema + replay controls"] --> MEDALLION["Governed storage<br/>Bronze · Silver · Gold"]
    MEDALLION --> MODEL["Semantic model"] --> SERVICE["Power BI Service"]
    MEDALLION --> OBS["Operational lineage<br/>freshness + run observability"]
    SERVICE --> ALERTS["External alert delivery"]
  end

  API -. approval + source SLO .-> INGEST
  EVENTS -. event contract .-> INGEST
  TELEMETRY -. telemetry contract .-> INGEST
  SPEC -. build, refresh, reconcile .-> MODEL

  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef specification fill:#F3E8FF,stroke:#7E22CE,stroke-width:2px,color:#581C87;
  classDef planned fill:#FEF3C7,stroke:#B45309,stroke-width:2px,color:#78350F;
  classDef blocked fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class CSV,PIPE,STORE,DASH implemented;
  class SPEC specification;
  class API,INGEST,MEDALLION,MODEL,SERVICE,OBS,ALERTS planned;
  class EVENTS,TELEMETRY blocked;
```

**Boundary:** the amber platform is an architecture direction. Production
ingestion, scheduling, service refresh, lineage signals, and external alerts
remain deferred. Event and telemetry analysis remains blocked by missing
governed source data.

## 3. V1, V2, and independent comparison sequence

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","actorBkg":"#F8FAFC","actorBorder":"#475569","actorTextColor":"#172033","signalColor":"#475569","signalTextColor":"#172033","noteBkgColor":"#DBEAFE","noteBorderColor":"#1D4ED8","noteTextColor":"#1E3A8A","activationBkgColor":"#DCFCE7","activationBorderColor":"#15803D","background":"#FFFFFF"},"sequence":{"useMaxWidth":true,"wrap":true,"diagramMarginX":30,"messageMargin":30}}}%%
sequenceDiagram
  autonumber
  actor Reviewer
  participant Runner as Orchestrator
  participant Source as Governed fixture
  participant V1 as V1 baseline
  participant V2 as V2 pipeline
  participant Gate as Independent comparator
  participant BI as Power BI evidence

  Note over Source,V2: CURRENT · implemented against one fixed synthetic cohort
  Reviewer->>Runner: Select source, contracts, mappings, policy, and run identities
  Runner->>Source: Verify schema, 32-row identity, and SHA-256
  Runner->>V1: Execute six-field declared/reconstructed baseline
  V1-->>Runner: Manifest, result exports, log, and checksums
  Runner->>V2: Execute 23-to-36-field pipeline
  V2-->>Runner: Curated data, DQ, warehouse, dashboard, manifest, and checksums

  rect rgb(219, 234, 254)
    Note over Runner,Gate: INDEPENDENTLY VERIFIED · comparator reads exported evidence
    Runner->>Gate: Evaluate PAR-001 through PAR-010
    Gate->>Gate: Recalculate shared rows/KPIs and validate approved differences
  end

  opt PLANNED · a genuine PBIX has been built and refreshed
    Runner->>BI: Read PBIX identity, refresh proof, model inventory, and exported DAX
    BI-->>Gate: Power BI-bound KPI evidence
  end

  alt Missing proof, failed control, or unapproved difference
    Gate-->>Reviewer: FAIL · machine-readable diagnostics, no success package
  else Required parity and approvals pass
    Gate-->>Reviewer: PASS · checksummed comparison package
  end
```

**Why it matters:** the independent gate cannot silently confirm the code it is
supposed to test. Power BI evidence is optional only because no PBIX is claimed
in the current repository.

## 4. Current bounded warehouse ERD

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"15px","primaryColor":"#DCFCE7","primaryTextColor":"#14532D","primaryBorderColor":"#15803D","lineColor":"#64748B","tertiaryColor":"#F8FAFC","background":"#FFFFFF"},"themeCSS":"foreignObject { overflow: visible !important; } .label div { overflow: visible !important; }","er":{"useMaxWidth":true,"diagramPadding":24,"layoutDirection":"TB","minEntityWidth":150,"minEntityHeight":60}}}%%
erDiagram
  DATE ||--o{ TICKET : "opened / resolved date"
  REGION ||--o{ TICKET : region
  SITE ||--o{ TICKET : site
  PRIORITY ||--o{ TICKET : priority
  STATUS ||--o{ TICKET : "current status"
  ROOT_CAUSE ||--o{ TICKET : "root cause"
  TICKET ||--|{ EVENT : "derived opened/resolved only"
  TICKET ||--|| SNAPSHOT : "one current-run snapshot"
  DATE ||--o{ SNAPSHOT : "snapshot date"
  STATUS ||--o{ SNAPSHOT : status

  TICKET {
    int ticket_key PK
    string ticket_id UK
    datetime opened_at_utc
    datetime resolved_at_utc
    decimal downtime_minutes
    int customers_affected
    decimal incident_severity
    boolean sla_met_flag
    boolean critical_flag
    boolean risk_flag
    string v2_run_id
  }
  EVENT {
    int event_key PK
    int ticket_key FK
    string event_type "Opened or Resolved"
    datetime event_timestamp_utc
    string v2_run_id
  }
  SNAPSHOT {
    int snapshot_date_key PK,FK
    int ticket_key PK,FK
    int status_key FK
    boolean open_flag
    string v2_run_id
  }
```

**Implemented scope:** the event rows are derived only from ticket-level opened
and resolved timestamps, and the snapshot table represents one current run.
Neither proves ordered status transitions, reopen history, or retained daily
history. Display aliases map to `fact_ticket`, `fact_ticket_event`,
`fact_ticket_daily_snapshot` and their real dimensions; product, category, team,
and customer-tier dimensions are omitted from the visual only to keep it legible.

## 5. Future retained-history and telemetry ERD — blocked inputs

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"15px","primaryColor":"#FEF3C7","primaryTextColor":"#78350F","primaryBorderColor":"#B45309","lineColor":"#B91C1C","tertiaryColor":"#FEE2E2","background":"#FFFFFF"},"themeCSS":"foreignObject { overflow: visible !important; } .label div { overflow: visible !important; }","er":{"useMaxWidth":true,"diagramPadding":24,"layoutDirection":"LR","minEntityWidth":160,"minEntityHeight":60}}}%%
erDiagram
  TICKET ||--o{ STATUS_EVENT : "requires ordered source"
  EVENT_TYPE ||--o{ STATUS_EVENT : classifies
  TICKET ||--o{ DAILY_HISTORY : "requires retained snapshots"
  DATE ||--o{ DAILY_HISTORY : "as-of date"
  SITE ||--o{ DEVICE : contains
  DEVICE ||--o{ TELEMETRY : emits

  STATUS_EVENT {
    string event_id PK
    string ticket_id FK
    datetime event_timestamp_utc
    string prior_status
    string new_status
    string source_sequence
  }
  DAILY_HISTORY {
    string ticket_id PK,FK
    date snapshot_date PK,FK
    string status
    int age_minutes
  }
  DEVICE {
    string device_id PK
    string site_id FK
    string governed_device_type
  }
  TELEMETRY {
    string observation_id PK
    string device_id FK
    datetime observed_at_utc
    decimal availability_pct
    decimal latency_ms
  }
```

**Status:** conceptual target only. Ordered transition/reopen history, repeated
as-of snapshots, device inventory, and network observations are
`BLOCKED_MISSING_DATA`. No fields above are inferred from the current ticket
snapshot.

## 6. Fail-closed DQ and alignment flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":32,"rankSpacing":42}}}%%
flowchart TB
  START["Start with fixed source, versions,<br/>mappings, policy, and identities"] --> ID{"Identity and contract checks pass?"}
  ID -->|No| DIAG["FAIL · diagnostics only"]
  ID -->|Yes| RUNS["Execute V1 and V2 independently"]

  RUNS --> V1{"V1 regression passes?"}
  RUNS --> V2{"V2 contract, DQ, warehouse,<br/>and dashboard gates pass?"}
  V1 -->|No| DIAG
  V2 -->|No| WITHHOLD["WITHHOLD · quarantine/failed manifest;<br/>no success publication"]
  WITHHOLD --> DIAG

  V1 -->|Yes| SERIAL["Read serialised V1 evidence"]
  V2 -->|Yes| SERIAL2["Read serialised V2 evidence"]
  SERIAL --> PAR["INDEPENDENT · PAR-001–PAR-010"]
  SERIAL2 --> PAR
  PAR --> APPROVAL{"Exact parity or approved<br/>intended correction?"}
  APPROVAL -->|No| DIAG
  APPROVAL -->|Yes| PACKAGE["PASS · publish immutable,<br/>checksummed comparison evidence"]

  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef verified fill:#DBEAFE,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A;
  classDef decision fill:#F8FAFC,stroke:#475569,stroke-width:2px,color:#172033;
  classDef failure fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class START,RUNS,SERIAL,SERIAL2 implemented;
  class PAR,PACKAGE verified;
  class ID,V1,V2,APPROVAL decision;
  class DIAG,WITHHOLD failure;
```

**Control principle:** a missing proof is not converted to `PASS`. Failure
diagnostics can be retained, while curated and comparison success artifacts
remain unpublished.

## 7. CI and release gates

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":30,"rankSpacing":42}}}%%
flowchart TB
  CHANGE["Pull request, main push,<br/>tag, or manual dispatch"] --> STRUCT["Fresh-clone structure gate<br/>contracts · mappings · 11 diagrams · action pins"]

  STRUCT --> V1["V1 workflow<br/>shared + baseline tests · verify · reproduce"]
  STRUCT --> V2["V2 workflow<br/>shared + V2 tests · deterministic pipeline"]
  STRUCT --> DOCS["Repository integrity workflow<br/>parse · safety · compile · structure report"]

  V1 --> RECON["Reconciliation workflow<br/>generate fresh V1 + V2 + comparison"]
  V2 --> RECON
  DOCS --> RECON
  RECON --> FULL{"Full validator passes<br/>with all runtime evidence?"}
  FULL -->|No| BLOCK["BLOCK · no success artifact"]
  FULL -->|Yes| UPLOAD["Upload isolated evidence<br/>and CI presentation dashboard"]

  UPLOAD --> RELEASE["Tag/manual release workflow<br/>rebuild chain from fresh checkout"]
  RELEASE --> FINAL{"Tests + full validator +<br/>source package checksum pass?"}
  FINAL -->|No| BLOCK
  FINAL -->|Yes| CANDIDATE["Validated release candidate"]

  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef verified fill:#DBEAFE,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A;
  classDef decision fill:#F8FAFC,stroke:#475569,stroke-width:2px,color:#172033;
  classDef failure fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class CHANGE,STRUCT,V1,V2,DOCS,RECON,RELEASE implemented;
  class UPLOAD,CANDIDATE verified;
  class FULL,FINAL decision;
  class BLOCK failure;
```

**Current control:** every action is commit-SHA pinned, failures are unmasked,
and artifacts upload only after successful gates. CI presentation output uses
isolated paths rather than the committed release dashboard.

## 8. Dashboard navigation and capability boundary

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":28,"rankSpacing":40}}}%%
flowchart TB
  HOME["CURRENT · Executive Overview"] --> OPS["Operations"]
  HOME --> ANALYSIS["Analysis"]
  HOME --> ASSURANCE["Assurance"]

  subgraph CURRENT["CURRENT · verified local synthetic HTML"]
    direction LR
    OPS --> P2["Volume & Backlog"]
    OPS --> P3["Priority & Severity"]
    OPS --> P4["Region & Site"]
    ANALYSIS --> P5["Product & Root Cause"]
    ANALYSIS --> P6["SLA & Lifecycle"]
    ANALYSIS --> P7["Risk & Critical"]
    ASSURANCE --> P8["Data Quality &<br/>V1-to-V2 Comparison"]
  end

  subgraph NOTCURRENT["NOT CURRENT · expansion boundary"]
    direction LR
    EVENTS["BLOCKED · Event transitions<br/>& reopen analysis"]
    NETWORK["BLOCKED · Device/network<br/>telemetry"]
    LIVE["PLANNED · Production<br/>live operations"]
    PREDICT["PLANNED · Predictive<br/>monitoring"]
  end

  P6 -. ordered event source required .-> EVENTS
  P4 -. device/telemetry source required .-> NETWORK
  HOME -. deployed service required .-> LIVE
  LIVE -. representative history/model required .-> PREDICT

  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef navigation fill:#F1F5F9,stroke:#475569,stroke-width:1.5px,color:#172033;
  classDef planned fill:#FEF3C7,stroke:#B45309,stroke-width:2px,color:#78350F;
  classDef blocked fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class HOME,P2,P3,P4,P5,P6,P7,P8 implemented;
  class OPS,ANALYSIS,ASSURANCE navigation;
  class LIVE,PREDICT planned;
  class EVENTS,NETWORK blocked;
```

**Interpretation:** “SLA & Lifecycle” means ticket-level duration and current
status for the fixed cohort. It does not claim ordered transitions, real-time
operations, or prediction.

## 9. Run and comparison lifecycle

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryColor":"#DCFCE7","primaryTextColor":"#14532D","primaryBorderColor":"#15803D","lineColor":"#64748B","noteBkgColor":"#DBEAFE","noteBorderColor":"#1D4ED8","background":"#FFFFFF"},"state":{"useMaxWidth":true}}}%%
stateDiagram-v2
  state "FAILED · diagnostics retained" as Failed
  state "REVIEW · approval required" as ApprovalRequired
  state "VERIFIED · independent comparison" as IndependentlyVerified
  state "PACKAGED · immutable evidence" as EvidencePackaged
  [*] --> IdentityChecked
  IdentityChecked --> Failed: identity / source / mapping invalid
  IdentityChecked --> V1Running: fixed inputs accepted
  V1Running --> Failed: regression fails
  V1Running --> V1Passed: manifest + checksums complete
  V1Passed --> V2Running
  V2Running --> Failed: contract / DQ / warehouse / dashboard fails
  V2Running --> V2Passed: immutable run complete
  V2Passed --> Comparing
  Comparing --> Failed: missing proof or unexplained difference
  Comparing --> ApprovalRequired: intended correction lacks exact approval
  ApprovalRequired --> Comparing: decision recorded
  Comparing --> IndependentlyVerified: PAR-001–PAR-010 pass
  IndependentlyVerified --> EvidencePackaged
  EvidencePackaged --> [*]
  Failed --> [*]

  classDef active fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef verified fill:#DBEAFE,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A;
  classDef review fill:#FEF3C7,stroke:#B45309,stroke-width:2px,color:#78350F;
  classDef failed fill:#FEE2E2,stroke:#B91C1C,stroke-width:2px,color:#7F1D1D;
  class IdentityChecked,V1Running,V1Passed,V2Running,V2Passed,Comparing active
  class IndependentlyVerified,EvidencePackaged verified
  class ApprovalRequired review
  class Failed failed
```

**Immutability rule:** reruns receive new identities. Failed runs may retain
diagnostics, but cannot be relabelled or promoted into successful packages.

## 10. Power BI build and evidence path

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","primaryTextColor":"#172033","lineColor":"#64748B","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","background":"#FFFFFF"},"flowchart":{"curve":"basis","htmlLabels":true,"nodeSpacing":30,"rankSpacing":42}}}%%
flowchart TB
  INPUT["CURRENT · successful V2<br/>curated CSV + run identity"] --> SPEC

  subgraph CURRENT["CURRENT · portable build specification"]
    direction LR
    SPEC["pRunRoot + Power Query<br/>contract/type checks"] --> MODEL["Star-model relationships<br/>+ governed DAX"]
    CATALOGUE["Page · visual · measure<br/>catalogues + theme"] --> REPORT["Eight specified pages"]
    MODEL --> REPORT
  end

  subgraph BUILD["PLANNED · must occur in genuine Power BI tooling"]
    direction LR
    REPORT --> PBIX["Build PBIX in Desktop"]
    PBIX --> REFRESH["Refresh + accessibility<br/>+ performance tests"]
    REFRESH --> EXPORT["Export DAX results<br/>+ model/page inventory"]
  end

  EXPORT --> RECON["Independent Python/SQL/<br/>comparison reconciliation"]
  RECON --> CLAIM{"All acceptance evidence<br/>bound to PBIX hash?"}
  CLAIM -->|No| STATIC["Remain a<br/>static build specification"]
  CLAIM -->|Yes| VERIFIED["Catalogue genuine PBIX,<br/>refresh, KPI, and screenshot evidence"]

  classDef implemented fill:#DCFCE7,stroke:#15803D,stroke-width:2px,color:#14532D;
  classDef specification fill:#F3E8FF,stroke:#7E22CE,stroke-width:2px,color:#581C87;
  classDef planned fill:#FEF3C7,stroke:#B45309,stroke-width:2px,color:#78350F;
  classDef verified fill:#DBEAFE,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A;
  classDef decision fill:#F8FAFC,stroke:#475569,stroke-width:2px,color:#172033;
  class INPUT implemented;
  class SPEC,MODEL,CATALOGUE,REPORT,STATIC specification;
  class PBIX,REFRESH,EXPORT,RECON planned;
  class CLAIM decision;
  class VERIFIED verified;
```

**Current claim:** the repository provides a portable build pack, not a PBIX.
HTML screenshots remain HTML presentation evidence and must never be relabelled
as Power BI screenshots.

## 11. Data-contract change control

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Segoe UI, Arial, sans-serif","fontSize":"16px","actorBkg":"#F8FAFC","actorBorder":"#475569","actorTextColor":"#172033","signalColor":"#475569","signalTextColor":"#172033","noteBkgColor":"#DCFCE7","noteBorderColor":"#15803D","noteTextColor":"#14532D","activationBkgColor":"#DBEAFE","activationBorderColor":"#1D4ED8","background":"#FFFFFF"},"sequence":{"useMaxWidth":true,"wrap":true,"diagramMarginX":30,"messageMargin":28}}}%%
sequenceDiagram
  autonumber
  participant Author
  participant Owner as Contract owner
  participant Tests as Contract tests
  participant Mapping as V1/V2 mappings
  participant Decision as Decision owner
  participant Release as Release gate

  Note over Author,Release: CURRENT · documented change-control contract
  Author->>Owner: Propose field, rule, KPI, or data-basis change
  Owner->>Tests: Require old/new fixtures and negative cases
  Tests-->>Owner: Return regression and failure-path evidence
  Owner->>Mapping: Update schema, transformation, KPI, and dashboard impact
  Mapping->>Decision: Request approval for breaking or intended difference

  alt Evidence incomplete or change unapproved
    Decision-->>Author: Return with missing evidence or reject
  else Approved and all gates pass
    Decision->>Release: Record decision and version/migration note
    Release->>Release: Run comparison and full repository validation
    Release-->>Author: Publish new immutable evidence identity
  end
```

**Governance boundary:** the diagram represents the repository’s documented
control process. It does not claim an external ticketing workflow, production
approval service, or automated organisational sign-off.
