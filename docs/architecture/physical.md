
# Physical Architecture

## Target Local Deployment

```mermaid
flowchart TD
    subgraph LOCAL[Local Windows Environment]
        subgraph SOURCES[Data Sources]
            A[PostgreSQL ERP]
            B[FastAPI CRM]
            C[CSV Files]
        end

        A --> D[Python Ingestion]
        B --> D
        C --> D

        subgraph LAKEHOUSE[Local Delta Lake]
            E[Bronze]
            F[Silver]
            G[Gold]
            E --> F --> G
        end

        D --> E
        S[Apache Spark] -. Processing .-> LAKEHOUSE
        G --> H[PostgreSQL Data Warehouse]
        I[dbt] -. SQL Transformations .-> H
        H --> J[Power BI Desktop]
        K[Airflow in Docker] -. Orchestration .-> D
        K -. Orchestration .-> S
        K -. Orchestration .-> I
    end
```

## Deployment Constraints

- Local execution for the MVP.
- Separate operational and analytical databases.
- Initial dataset: 100,000 order lines.
- Progressive scaling to 1 million rows.
- Cloud deployment deferred to V1.
