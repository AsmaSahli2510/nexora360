
import argparse
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ERP = ROOT / "data" / "source" / "erp"
CRM = ROOT / "data" / "source" / "crm"

START = datetime(2025, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 11, 15, tzinfo=timezone.utc)


def read_csv(filename):
    with (ERP / filename).open(
        encoding="utf-8", newline=""
    ) as f:
        return list(csv.DictReader(f))


def timestamp(value):
    return value.isoformat().replace("+00:00", "Z")


def millimes(value):
    return int(Decimal(value) * 1000)


def money(value):
    return f"{value // 1000}.{value % 1000:03d}"


def generate(seed, orders, lines):

    rng = random.Random(seed)

    products = read_csv("products.csv")
    stores = read_csv("stores.csv")

    with (CRM / "customers.json").open(
        encoding="utf-8"
    ) as f:
        customers = json.load(f)

    # Allocate exactly the requested number of lines.
    counts = [1] * orders

    for _ in range(lines - orders):
        counts[rng.randrange(orders)] += 1

    item_id = 0
    return_id = 0

    with (
        (ERP / "orders.csv").open(
            "w", newline="", encoding="utf-8"
        ) as orders_file,
        (ERP / "order_items.csv").open(
            "w", newline="", encoding="utf-8"
        ) as items_file,
        (ERP / "payments.csv").open(
            "w", newline="", encoding="utf-8"
        ) as payments_file,
        (ERP / "returns.csv").open(
            "w", newline="", encoding="utf-8"
        ) as returns_file
    ):

        ow = csv.writer(orders_file)
        iw = csv.writer(items_file)
        pw = csv.writer(payments_file)
        rw = csv.writer(returns_file)

        ow.writerow([
            "order_id", "customer_id", "store_id",
            "order_date", "channel", "status", "updated_at"
        ])

        iw.writerow([
            "order_item_id", "order_id", "product_id",
            "quantity", "unit_price", "unit_cost",
            "discount_amount", "updated_at"
        ])

        pw.writerow([
            "payment_id", "order_id", "payment_date",
            "amount", "payment_method", "status", "updated_at"
        ])

        rw.writerow([
            "return_id", "order_item_id", "return_date",
            "returned_quantity", "refund_amount", "updated_at"
        ])

        for order_id in range(1, orders + 1):

            customer = rng.choice(customers)
            store = rng.choice(stores)

            order_date = START + timedelta(
                seconds=rng.randrange(
                    int((END - START).total_seconds())
                )
            )

            date = timestamp(order_date)
            channel = rng.choice(["STORE", "ONLINE"])

            status = rng.choices(
                ["COMPLETED", "CANCELLED"],
                weights=[96, 4]
            )[0]

            ow.writerow([
                order_id,
                customer["customer_id"],
                store["store_id"],
                date, channel, status, date
            ])

            total = 0

            for _ in range(counts[order_id - 1]):

                item_id += 1
                product = rng.choice(products)
                quantity = rng.randint(1, 5)

                price = millimes(product["unit_price"])
                cost = millimes(product["unit_cost"])

                discount_rate = rng.choices(
                    [0, 5, 10, 15, 20],
                    weights=[60, 15, 15, 7, 3]
                )[0]

                gross = price * quantity
                discount = gross * discount_rate // 100
                net = gross - discount

                total += net

                iw.writerow([
                    item_id,
                    order_id,
                    product["product_id"],
                    quantity,
                    money(price),
                    money(cost),
                    money(discount),
                    date
                ])

                # Generate occasional product returns.
                if (
                    status == "COMPLETED"
                    and rng.random() < 0.03
                ):
                    return_id += 1

                    returned = rng.randint(1, quantity)
                    refund = net * returned // quantity

                    return_date = timestamp(
                        order_date + timedelta(
                            days=rng.randint(1, 30)
                        )
                    )

                    rw.writerow([
                        return_id,
                        item_id,
                        return_date,
                        returned,
                        money(refund),
                        return_date
                    ])

            payment_date = timestamp(
                order_date + timedelta(minutes=1)
            )

            payment_status = (
                "SUCCESS"
                if status == "COMPLETED"
                else "FAILED"
            )

            pw.writerow([
                order_id,
                order_id,
                payment_date,
                money(total),
                rng.choice(["CASH", "CARD", "TRANSFER"]),
                payment_status,
                payment_date
            ])

    print(f"orders.csv: {orders:,} rows")
    print(f"order_items.csv: {item_id:,} rows")
    print(f"payments.csv: {orders:,} rows")
    print(f"returns.csv: {return_id:,} rows")
    print("\nTransaction generation completed.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--orders", type=int, default=40000)
    parser.add_argument("--lines", type=int, default=100000)

    args = parser.parse_args()

    if args.orders <= 0 or args.lines < args.orders:
        parser.error(
            "Orders must be positive and lines >= orders."
        )

    generate(**vars(args))
