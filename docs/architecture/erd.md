
# Nexora360 — Source Data Model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    STORES ||--o{ ORDERS : receives
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    ORDERS ||--o{ PAYMENTS : has
    ORDER_ITEMS ||--o{ RETURNS : generates
    SUPPLIERS ||--o{ PRODUCTS : supplies
    SUPPLIERS ||--o{ DELIVERIES : ships
    WAREHOUSES ||--o{ DELIVERIES : receives
    WAREHOUSES ||--o{ STOCK_MOVEMENTS : records
    PRODUCTS ||--o{ STOCK_MOVEMENTS : moves
    WAREHOUSES ||--o{ INVENTORY : contains
    PRODUCTS ||--o{ INVENTORY : tracked_in

    CUSTOMERS {
        bigint customer_id PK
        string customer_name
        string region
        string segment
    }

    ORDERS {
        bigint order_id PK
        bigint customer_id FK
        bigint store_id FK
        timestamp order_date
        string status
        string channel
    }

    ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id FK
        bigint product_id FK
        int quantity
        decimal unit_price
        decimal unit_cost
        decimal discount_amount
    }

    PRODUCTS {
        bigint product_id PK
        bigint supplier_id FK
        string product_name
        string category
    }

    STORES {
        bigint store_id PK
        string store_name
        string region
    }

    SUPPLIERS {
        bigint supplier_id PK
        string supplier_name
        string country
    }

    WAREHOUSES {
        bigint warehouse_id PK
        string warehouse_name
        int capacity
    }

    PAYMENTS {
        bigint payment_id PK
        bigint order_id FK
        decimal amount
        string status
    }

    RETURNS {
        bigint return_id PK
        bigint order_item_id FK
        int returned_quantity
        decimal refund_amount
    }

    STOCK_MOVEMENTS {
        bigint movement_id PK
        bigint product_id FK
        bigint warehouse_id FK
        string movement_type
        int quantity
    }

    DELIVERIES {
        bigint delivery_id PK
        bigint supplier_id FK
        bigint warehouse_id FK
        date expected_date
        date actual_date
    }

    INVENTORY {
        date snapshot_date PK
        bigint product_id PK, FK
        bigint warehouse_id PK, FK
        int stock_quantity
    }
```

## Notes

- ERP entities are stored in PostgreSQL.
- Customers are provided by the simulated CRM API.
- Deliveries and inventory are provided as CSV files.
- Relationships across sources are logical relationships,
  validated during data integration.
- This is the operational source model, not the
  analytical star schema.
- Complete field definitions are in the source contracts.
