# SLA Logic

```mermaid
flowchart TD

A[Incident] --> B{Priority Level}

B -->|High| C[Immediate Response]
B -->|Medium| D[Standard SLA]
B -->|Low| E[Deferred Handling]

C --> F[Quick Resolution]
D --> F
E --> F

F --> G[Ticket Closed]
```
