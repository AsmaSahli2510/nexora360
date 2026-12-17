
import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ERP_DIR = ROOT / "data" / "source" / "erp"
CRM_DIR = ROOT / "data" / "source" / "crm"

TIMESTAMP = "2024-12-01T00:00:00Z"

CITIES = [
    ("Tunis", "Grand Tunis"),
    ("Ariana", "Grand Tunis"),
    ("Ben Arous", "Grand Tunis"),
    ("Bizerte", "North"),
    ("Nabeul", "North"),
    ("Beja", "North"),
    ("Sousse", "Centre"),
    ("Monastir", "Centre"),
    ("Sfax", "Centre"),
    ("Gabes", "South"),
    ("Medenine", "South")
]

CATEGORIES = [
    "Electronics",
    "Computers",
    "Home Appliances",
    "Accessories",
    "Office Supplies"
]


def write_csv(filename, rows):
    path = ERP_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"{filename}: {len(rows):,} rows")


def generate(seed, stores, warehouses,
             suppliers, products, customers):

    rng = random.Random(seed)

    ERP_DIR.mkdir(parents=True, exist_ok=True)
    CRM_DIR.mkdir(parents=True, exist_ok=True)

    # Stores
    store_rows = []

    for i in range(1, stores + 1):
        city, region = rng.choice(CITIES)

        store_rows.append({
            "store_id": i,
            "store_name": f"Store {i:03d}",
            "city": city,
            "region": region
        })

    write_csv("stores.csv", store_rows)

    # Warehouses
    warehouse_rows = []

    for i in range(1, warehouses + 1):
        city, region = rng.choice(CITIES)

        warehouse_rows.append({
            "warehouse_id": i,
            "warehouse_name": f"Warehouse {i:03d}",
            "city": city,
            "region": region,
            "capacity": rng.randint(20000, 100000),
            "updated_at": TIMESTAMP
        })

    write_csv("warehouses.csv", warehouse_rows)

    # Suppliers
    supplier_rows = []

    for i in range(1, suppliers + 1):
        city, _ = rng.choice(CITIES)

        supplier_rows.append({
            "supplier_id": i,
            "supplier_name": f"Supplier {i:03d}",
            "country": "Tunisia",
            "city": city,
            "updated_at": TIMESTAMP
        })

    write_csv("suppliers.csv", supplier_rows)

    # Products
    product_rows = []

    for i in range(1, products + 1):
        category = rng.choice(CATEGORIES)

        price = rng.randint(10, 5000) * 1000
        cost = price * rng.randint(50, 85) // 100

        product_rows.append({
            "product_id": i,
            "product_name": f"{category} {i:04d}",
            "category": category,
            "supplier_id": rng.randint(1, suppliers),
            "unit_price": f"{price // 1000}.{price % 1000:03d}",
            "unit_cost": f"{cost // 1000}.{cost % 1000:03d}",
            "updated_at": TIMESTAMP
        })

    write_csv("products.csv", product_rows)

    # Customers
    customer_rows = []

    for i in range(1, customers + 1):
        city, region = rng.choice(CITIES)

        customer_rows.append({
            "customer_id": i,
            "customer_name": f"Customer {i:05d}",
            "city": city,
            "region": region,
            "segment": rng.choice(["B2B", "B2C"]),
            "created_at": TIMESTAMP,
            "updated_at": TIMESTAMP
        })

    with (CRM_DIR / "customers.json").open(
        "w", encoding="utf-8"
    ) as f:
        json.dump(customer_rows, f, indent=2,
                  ensure_ascii=False)

    print(f"customers.json: {len(customer_rows):,} records")
    print("\nReference data generation completed.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--stores", type=int, default=20)
    parser.add_argument("--warehouses", type=int, default=5)
    parser.add_argument("--suppliers", type=int, default=50)
    parser.add_argument("--products", type=int, default=1000)
    parser.add_argument("--customers", type=int, default=10000)

    args = parser.parse_args()

    if min(args.stores, args.warehouses,
           args.suppliers, args.products,
           args.customers) <= 0:
        parser.error("All volumes must be positive.")

    generate(**vars(args))
