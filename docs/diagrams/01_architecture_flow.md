# Architecture Flow

```mermaid
flowchart LR

A[Raw Ticket Data CSV] --> B[Python Data Cleaning]
B --> C[Feature Engineering]

C --> D[Processed Dataset]
D --> E[(PostgreSQL Database)]

E --> F[SQL Analysis]
F --> G[Insights]

G --> H[Power BI Dashboard]
H --> I[Business Decisions]
```
