# Alert Triage Flow

```mermaid
flowchart TD

A[Alert Triggered] --> B{Critical?}

B -- Yes --> C[Escalate Immediately]
B -- No --> D[Queue Ticket]

C --> E[Assign Engineer]
D --> E

E --> F[Resolve Issue]
F --> G[Close Ticket]
```
