
# Synthetic Dataset

## Configuration

- Random seed: 42
- Python: 3.11.9
- Currency: TND
- Monetary precision: 3 decimal places
- Inventory period: November 2026
- Data classification: Fully synthetic

## Dataset Volumes

| Entity | Records |
|---|---:|
| Stores | 20 |
| Warehouses | 5 |
| Suppliers | 50 |
| Products | 1000 |
| Customers | 10000 |
| Orders | 40000 |
| Order items | 100000 |
| Payments | 40000 |
| Returns | 2823 |
| Stock movements | 77329 |
| Inventory snapshots | 150000 |
| Deliveries | 7356 |
| Total | 428583 |

## Reproduction

```bash
python src/generators/generate_reference_data.py
python src/generators/generate_transactions.py
python src/generators/generate_logistics.py
python tests/test_source_data.py
```

## Validation

- Primary key uniqueness: PASS
- Referential integrity checks: PASS
- Order lines and monetary validation: PASS
- Payment reconciliation: PASS
- Returns validation: PASS
- Stock movements and capacity: PASS
- Inventory snapshots: PASS
- Deliveries validation: PASS
- SHA-256 reproducibility: PASS

## Limitations

- Data is generated using simulated business rules.
- No real customer or financial information is used.
- Logistics movements are not yet linked to sales.
- The initial validator is configured for default volumes.
- Daily stock reconciliation requires additional tests.

## References

- Source schemas: contracts/source-contracts.md
- Entity relationship diagram: architecture/erd.md
- KPI dictionary: kpi-dictionary.md
