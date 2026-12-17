
# Nexora360

### Enterprise Data Intelligence Platform

Nexora360 is an end-to-end data platform designed to transform enterprise data into actionable business insights.

## Business Context

A fictional retail company operates multiple stores, warehouses and e-commerce channels. Its business data is distributed across ERP, CRM and logistics systems.

Nexora360 aims to centralize, process and analyze these data sources to support business decisions.

## Objectives

- Integrate heterogeneous data sources.
- Build reliable and reproducible data pipelines.
- Implement a Medallion Lakehouse architecture.
- Design an analytical Data Warehouse.
- Ensure data quality and traceability.
- Deliver interactive business dashboards.

## Architecture

```mermaid
flowchart TD
    A[PostgreSQL ERP] --> D[Python Ingestion]
    B[CRM API] --> D
    C[Logistics CSV] --> D
    D --> E[Bronze Layer]
    E --> F[Silver Layer]
    F --> G[Gold Layer]
    G --> H[PostgreSQL Data Warehouse]
    H --> I[Power BI]
    J[Apache Airflow] -. Orchestration .-> D
    J -. Orchestration .-> F
    J -. Orchestration .-> H
```

## Target Technology Stack

| Domain | Technology |
|---|---|
| Data Sources | PostgreSQL, REST API, CSV |
| Data Engineering | Python |
| Big Data | Apache Spark |
| Lakehouse | Parquet, Delta Lake |
| Data Warehouse | PostgreSQL |
| Analytics Engineering | dbt |
| Orchestration | Apache Airflow |
| Business Intelligence | Power BI |
| Infrastructure | Docker |
| Version Control | Git and GitHub |

## Roadmap

- [x] Business requirements and project scope
- [x] Architecture selection
- [ ] Synthetic data generation
- [ ] Multi-source ingestion
- [ ] Medallion Lakehouse
- [ ] Data Warehouse and dbt
- [ ] Data quality and orchestration
- [ ] Power BI dashboards
- [ ] Demand forecasting
- [ ] AI Data Copilot
- [ ] Cloud deployment

## Project Status

Under development — MVP v0.1

All datasets are synthetic and generated for educational purposes.

## Author

Asma Sahli

## License

MIT License
