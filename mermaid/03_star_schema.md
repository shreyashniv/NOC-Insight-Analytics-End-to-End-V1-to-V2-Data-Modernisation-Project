# Star Schema

```mermaid
erDiagram

FACT_TICKETS {
    int ticket_id
    string region
    string product_area
    string priority
    int downtime_min
    float error_rate_pct
    int customers_affected
}

DIM_REGION {
    string region
}

DIM_PRODUCT {
    string product_area
}

DIM_PRIORITY {
    string priority
}

FACT_TICKETS ||--|| DIM_REGION : belongs_to
FACT_TICKETS ||--|| DIM_PRODUCT : belongs_to
FACT_TICKETS ||--|| DIM_PRIORITY : belongs_to
```
