# Data Lineage

```mermaid
flowchart TD

A[Raw Data] --> B[Cleaning]
B --> C[Remove Nulls]
C --> D[Drop Columns]
D --> E[Standardize Columns]

E --> F[Feature Engineering]
F --> G[Flags & Severity]

G --> H[Final Dataset]
H --> I[(Database)]
I --> J[SQL Analysis]
J --> K[Dashboard]
```
