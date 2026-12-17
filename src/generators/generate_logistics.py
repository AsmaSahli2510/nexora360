
import argparse
import csv
import random
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ERP = ROOT / "data" / "source" / "erp"
LOGISTICS = ROOT / "data" / "source" / "logistics"

START = date(2026, 11, 1)


def read_csv(filename):
    with (ERP / filename).open(
        encoding="utf-8", newline=""
    ) as f:
        return list(csv.DictReader(f))


def generate(seed, days):

    rng = random.Random(seed)

    products = read_csv("products.csv")
    warehouses = read_csv("warehouses.csv")

    LOGISTICS.mkdir(parents=True, exist_ok=True)

    movement_id = 0
    delivery_id = 0
    inventory_count = 0

    with (
        (ERP / "stock_movements.csv").open(
            "w", newline="", encoding="utf-8"
        ) as movements_file,
        (LOGISTICS / "inventory.csv").open(
            "w", newline="", encoding="utf-8"
        ) as inventory_file,
        (LOGISTICS / "deliveries.csv").open(
            "w", newline="", encoding="utf-8"
        ) as deliveries_file
    ):

        mw = csv.writer(movements_file)
        iw = csv.writer(inventory_file)
        dw = csv.writer(deliveries_file)

        mw.writerow([
            "movement_id", "product_id", "warehouse_id",
            "movement_date", "movement_type",
            "quantity", "updated_at"
        ])

        iw.writerow([
            "snapshot_date", "warehouse_id",
            "product_id", "stock_quantity"
        ])

        dw.writerow([
            "delivery_id", "supplier_id", "warehouse_id",
            "expected_date", "actual_date",
            "expected_quantity", "delivered_quantity"
        ])

        for warehouse in warehouses:

            warehouse_id = warehouse["warehouse_id"]
            capacity = int(warehouse["capacity"])

            stocks = {}
            total_stock = 0

            # Generate opening stock.
            opening_date = (
                START - timedelta(days=1)
            ).isoformat() + "T00:00:00Z"

            initial_limit = capacity // (2 * len(products))

            for product in products:

                pid = product["product_id"]
                quantity = rng.randint(0, initial_limit)

                stocks[pid] = quantity
                total_stock += quantity

                if quantity > 0:
                    movement_id += 1

                    mw.writerow([
                        movement_id, pid, warehouse_id,
                        opening_date, "IN",
                        quantity, opening_date
                    ])

            # Generate daily stock movements.
            for offset in range(days):

                day = START + timedelta(days=offset)
                ts = day.isoformat() + "T09:00:00Z"

                receipts = defaultdict(int)

                for product in products:

                    pid = product["product_id"]
                    supplier_id = product["supplier_id"]

                    action = rng.random()

                    # Outgoing stock.
                    if action < 0.35:

                        quantity = min(
                            stocks[pid],
                            rng.randint(1, 8)
                        )

                        if quantity > 0:
                            stocks[pid] -= quantity
                            total_stock -= quantity

                            movement_id += 1

                            mw.writerow([
                                movement_id,
                                pid, warehouse_id,
                                ts, "OUT",
                                quantity, ts
                            ])

                    # Incoming stock.
                    elif action < 0.55:

                        quantity = min(
                            capacity - total_stock,
                            rng.randint(1, 10)
                        )

                        if quantity > 0:
                            stocks[pid] += quantity
                            total_stock += quantity

                            receipts[supplier_id] += quantity
                            movement_id += 1

                            mw.writerow([
                                movement_id,
                                pid, warehouse_id,
                                ts, "IN",
                                quantity, ts
                            ])

                    # Daily inventory snapshot.
                    iw.writerow([
                        day.isoformat(),
                        warehouse_id,
                        pid,
                        stocks[pid]
                    ])

                    inventory_count += 1

                # Generate supplier deliveries.
                for supplier_id, delivered in sorted(
                    receipts.items()
                ):

                    delivery_id += 1

                    late = rng.random() < 0.15
                    incomplete = rng.random() < 0.08

                    expected_date = (
                        day - timedelta(days=rng.randint(1, 3))
                        if late else day
                    )

                    expected_quantity = (
                        delivered + rng.randint(1, 20)
                        if incomplete else delivered
                    )

                    dw.writerow([
                        delivery_id,
                        supplier_id,
                        warehouse_id,
                        expected_date.isoformat(),
                        day.isoformat(),
                        expected_quantity,
                        delivered
                    ])

    print(f"stock_movements.csv: {movement_id:,} rows")
    print(f"inventory.csv: {inventory_count:,} rows")
    print(f"deliveries.csv: {delivery_id:,} rows")
    print("\nLogistics generation completed.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--days", type=int, default=30)

    args = parser.parse_args()

    if args.days <= 0:
        parser.error("Days must be positive.")

    generate(**vars(args))
