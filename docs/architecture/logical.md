
# Logical Architecture

## System Context

```mermaid
flowchart LR
    ERP[ERP System] --> N[Nexora360]
    CRM[CRM System] --> N
    LOG[Logistics System] --> N
    N --> CEO[Executive Management]
    N --> SALES[Sales Manager]
    N --> FIN[Financial Controller]
    N --> LM[Logistics Manager]
    DE[Data Engineer] --> N
```

## Internal Data Flow

```mermaid
flowchart TD
    A[Data Sources] --> B[Data Ingestion]
    B --> C[Raw Data Storage]
    C --> D[Data Cleaning and Validation]
    D --> E[Business Transformations]
    D --> Q[Quarantine]
    E --> F[Analytical Storage]
    F --> G[Business Intelligence]
    H[Orchestration] -.-> B
    H -.-> D
    H -.-> F
```
