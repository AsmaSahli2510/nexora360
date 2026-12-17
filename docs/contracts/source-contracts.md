
# Source Data Contracts

## General Configuration

- Schema version: 1.0
- Currency: TND
- Timestamp standard: ISO 8601, UTC
- Decimal precision: 3 digits for monetary amounts
- Data classification: Synthetic
- Initial volume: 100,000 order lines
- Random seed: 42
- Processing mode: Batch

## 1. Orders — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| order_id | BIGINT | Primary key |
| customer_id | BIGINT | Required |
| store_id | BIGINT | Foreign key |
| order_date | TIMESTAMP | Required |
| channel | VARCHAR | STORE or ONLINE |
| status | VARCHAR | COMPLETED or CANCELLED |
| updated_at | TIMESTAMP | Required |

## 2. Order Items — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| order_item_id | BIGINT | Primary key |
| order_id | BIGINT | Foreign key |
| product_id | BIGINT | Foreign key |
| quantity | INTEGER | Greater than zero |
| unit_price | DECIMAL(15,3) | Non-negative |
| unit_cost | DECIMAL(15,3) | Non-negative |
| discount_amount | DECIMAL(15,3) | Non-negative, line total |
| updated_at | TIMESTAMP | Required |

## 3. Products — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| product_id | BIGINT | Primary key |
| product_name | VARCHAR | Required |
| category | VARCHAR | Required |
| supplier_id | BIGINT | Foreign key |
| unit_price | DECIMAL(15,3) | Non-negative |
| unit_cost | DECIMAL(15,3) | Non-negative |
| updated_at | TIMESTAMP | Required |

## 4. Customers — CRM API

| Field | Data Type | Constraint |
|---|---|---|
| customer_id | BIGINT | Unique |
| customer_name | STRING | Synthetic |
| city | STRING | Required |
| region | STRING | Required |
| segment | STRING | B2B or B2C |
| created_at | STRING | ISO 8601 |
| updated_at | STRING | ISO 8601 |

## 5. Stores — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| store_id | BIGINT | Primary key |
| store_name | VARCHAR | Required |
| city | VARCHAR | Required |
| region | VARCHAR | Required |

## 6. Returns — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| return_id | BIGINT | Primary key |
| order_item_id | BIGINT | Foreign key |
| return_date | TIMESTAMP | Required |
| returned_quantity | INTEGER | Positive |
| refund_amount | DECIMAL(15,3) | Non-negative |
| updated_at | TIMESTAMP | Required |

## 7. Deliveries — CSV

| Field | Data Type | Constraint |
|---|---|---|
| delivery_id | BIGINT | Unique |
| supplier_id | BIGINT | Required |
| warehouse_id | BIGINT | Required |
| expected_date | DATE | Required |
| actual_date | DATE | Nullable |
| expected_quantity | INTEGER | Positive |
| delivered_quantity | INTEGER | Non-negative |

## 8. Inventory — CSV

| Field | Data Type | Constraint |
|---|---|---|
| snapshot_date | DATE | Required |
| warehouse_id | BIGINT | Required |
| product_id | BIGINT | Required |
| stock_quantity | INTEGER | Non-negative |

Composite key:
snapshot_date + warehouse_id + product_id

## Ingestion Metadata

Every ingested record must include:

- event_id
- source
- event_time
- ingest_time
- schema_version

## Data Quality Rules

- No duplicate business keys in the Silver layer.
- No missing mandatory identifiers.
- No negative prices or stock quantities.
- All foreign keys must reference valid records.
- Discount cannot exceed the gross line amount.
- Total returned quantity cannot exceed ordered quantity.
- Refunds cannot exceed the net line amount.
- Invalid records must be quarantined.


## 9. Suppliers — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| supplier_id | BIGINT | Primary key |
| supplier_name | VARCHAR | Required |
| country | VARCHAR | Required |
| city | VARCHAR | Required |
| updated_at | TIMESTAMP | Required |

Grain: One supplier.

## 10. Warehouses — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| warehouse_id | BIGINT | Primary key |
| warehouse_name | VARCHAR | Required |
| city | VARCHAR | Required |
| region | VARCHAR | Required |
| capacity | INTEGER | Positive |
| updated_at | TIMESTAMP | Required |

Grain: One warehouse.

## 11. Payments — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| payment_id | BIGINT | Primary key |
| order_id | BIGINT | Foreign key |
| payment_date | TIMESTAMP | Required |
| amount | DECIMAL(15,3) | Positive |
| payment_method | VARCHAR | CASH, CARD or TRANSFER |
| status | VARCHAR | SUCCESS, FAILED or PENDING |
| updated_at | TIMESTAMP | Required |

Grain: One payment transaction.

No real banking or card information is stored.

## 12. Stock Movements — PostgreSQL

| Field | Data Type | Constraint |
|---|---|---|
| movement_id | BIGINT | Primary key |
| product_id | BIGINT | Foreign key |
| warehouse_id | BIGINT | Foreign key |
| movement_date | TIMESTAMP | Required |
| movement_type | VARCHAR | IN or OUT |
| quantity | INTEGER | Positive |
| updated_at | TIMESTAMP | Required |

Grain: One stock movement.

IN increases inventory.
OUT decreases inventory.

## Additional Conventions

- All event timestamps use UTC.
- Customer IDs link ERP orders to CRM customers.
- Cross-source relationships are validated during ingestion.
- Inventory quantities must remain non-negative.
- All personal and commercial data is fictional.
