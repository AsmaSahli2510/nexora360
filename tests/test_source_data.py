
import csv
import json
from decimal import Decimal
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source"
ERP = SOURCE / "erp"
CRM = SOURCE / "crm"
LOG = SOURCE / "logistics"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique_index(rows, key):
    result = {}

    for row in rows:
        identifier = int(row[key])

        check(identifier > 0, f"Invalid ID: {key}")
        check(identifier not in result,
              f"Duplicate {key}: {identifier}")

        result[identifier] = row

    return result


def validate():

    # 1. Reference data and primary keys

    products = unique_index(
        read_csv(ERP / "products.csv"), "product_id"
    )

    stores = unique_index(
        read_csv(ERP / "stores.csv"), "store_id"
    )

    suppliers = unique_index(
        read_csv(ERP / "suppliers.csv"), "supplier_id"
    )

    warehouses = unique_index(
        read_csv(ERP / "warehouses.csv"), "warehouse_id"
    )

    with (CRM / "customers.json").open(
        encoding="utf-8"
    ) as f:
        customers = unique_index(
            json.load(f), "customer_id"
        )

    for product in products.values():
        check(int(product["supplier_id"]) in suppliers,
              "Unknown supplier")

        check(Decimal(product["unit_price"]) >= 0,
              "Negative product price")

        check(Decimal(product["unit_cost"]) >= 0,
              "Negative product cost")

    print("[PASS] Reference data and primary keys")

    # 2. Orders and foreign keys

    orders = unique_index(
        read_csv(ERP / "orders.csv"), "order_id"
    )

    for order in orders.values():
        check(int(order["customer_id"]) in customers,
              "Unknown customer")

        check(int(order["store_id"]) in stores,
              "Unknown store")

        check(order["status"] in ["COMPLETED", "CANCELLED"],
              "Invalid order status")

    print("[PASS] Orders and foreign keys")

    # 3. Order items and monetary amounts

    items = unique_index(
        read_csv(ERP / "order_items.csv"), "order_item_id"
    )

    totals = defaultdict(Decimal)

    for item in items.values():

        order_id = int(item["order_id"])

        check(order_id in orders, "Unknown order")
        check(int(item["product_id"]) in products,
              "Unknown product")

        quantity = int(item["quantity"])
        price = Decimal(item["unit_price"])
        cost = Decimal(item["unit_cost"])
        discount = Decimal(item["discount_amount"])

        check(quantity > 0, "Invalid quantity")
        check(price >= 0 and cost >= 0,
              "Invalid monetary value")

        gross = quantity * price

        check(0 <= discount <= gross,
              "Invalid discount")

        totals[order_id] += gross - discount

    check(set(totals) == set(orders),
          "Order without items")

    check(len(orders) == 40000,
          "Unexpected order count")

    check(len(items) == 100000,
          "Unexpected order line count")

    print("[PASS] Order items and monetary amounts")

    # 4. Payments

    payments = unique_index(
        read_csv(ERP / "payments.csv"), "payment_id"
    )

    paid_orders = set()

    for payment in payments.values():

        oid = int(payment["order_id"])

        check(oid in orders, "Unknown payment order")
        check(oid not in paid_orders, "Duplicate payment")

        check(Decimal(payment["amount"]) == totals[oid],
              "Payment amount mismatch")

        expected = (
            "SUCCESS"
            if orders[oid]["status"] == "COMPLETED"
            else "FAILED"
        )

        check(payment["status"] == expected,
              "Payment status mismatch")

        paid_orders.add(oid)

    check(paid_orders == set(orders),
          "Missing payment record")

    print("[PASS] Payments reconciliation")

    # 5. Returns

    returns = unique_index(
        read_csv(ERP / "returns.csv"), "return_id"
    )

    returned = defaultdict(int)
    refunds = defaultdict(Decimal)

    for ret in returns.values():

        item_id = int(ret["order_item_id"])

        check(item_id in items, "Unknown returned item")

        item = items[item_id]
        oid = int(item["order_id"])

        check(orders[oid]["status"] == "COMPLETED",
              "Return on cancelled order")

        quantity = int(ret["returned_quantity"])
        refund = Decimal(ret["refund_amount"])

        check(quantity > 0 and refund >= 0,
              "Invalid return")

        returned[item_id] += quantity
        refunds[item_id] += refund

        net = (
            int(item["quantity"])
            * Decimal(item["unit_price"])
            - Decimal(item["discount_amount"])
        )

        check(returned[item_id] <= int(item["quantity"]),
              "Excess returned quantity")

        check(refunds[item_id] <= net,
              "Excess refund")

    print("[PASS] Returns validation")

    # 6. Inventory movements

    movements = unique_index(
        read_csv(ERP / "stock_movements.csv"),
        "movement_id"
    )

    balances = defaultdict(int)
    warehouse_totals = defaultdict(int)

    for movement in movements.values():

        pid = int(movement["product_id"])
        wid = int(movement["warehouse_id"])
        qty = int(movement["quantity"])
        kind = movement["movement_type"]

        check(pid in products, "Unknown stock product")
        check(wid in warehouses, "Unknown warehouse")
        check(qty > 0, "Invalid movement quantity")
        check(kind in ["IN", "OUT"], "Invalid movement type")

        difference = qty if kind == "IN" else -qty

        balances[(wid, pid)] += difference
        warehouse_totals[wid] += difference

        check(balances[(wid, pid)] >= 0,
              "Negative stock balance")

        check(
            0 <= warehouse_totals[wid]
            <= int(warehouses[wid]["capacity"]),
            "Warehouse capacity exceeded"
        )

    print("[PASS] Stock movements and capacity")

    # 7. Inventory snapshots

    inventory = read_csv(LOG / "inventory.csv")
    keys = set()
    latest = {}

    for row in inventory:

        wid = int(row["warehouse_id"])
        pid = int(row["product_id"])
        day = row["snapshot_date"]
        qty = int(row["stock_quantity"])

        key = (day, wid, pid)

        check(key not in keys,
              "Duplicate inventory snapshot")

        check(wid in warehouses and pid in products,
              "Invalid inventory relationship")

        check(qty >= 0, "Negative inventory")

        keys.add(key)

        if (wid, pid) not in latest or day > latest[(wid, pid)][0]:
            latest[(wid, pid)] = (day, qty)

    for key, (_, quantity) in latest.items():
        check(quantity == balances[key],
              "Final inventory balance mismatch")

    check(len(inventory) == len(products) * len(warehouses) * 30,
          "Unexpected inventory count")

    print("[PASS] Inventory snapshots")

    # 8. Deliveries

    deliveries = unique_index(
        read_csv(LOG / "deliveries.csv"), "delivery_id"
    )

    for delivery in deliveries.values():

        check(int(delivery["supplier_id"]) in suppliers,
              "Unknown delivery supplier")

        check(int(delivery["warehouse_id"]) in warehouses,
              "Unknown delivery warehouse")

        expected = int(delivery["expected_quantity"])
        delivered = int(delivery["delivered_quantity"])

        check(expected > 0 and 0 <= delivered <= expected,
              "Invalid delivery quantity")

    print("[PASS] Deliveries validation")

    print("\nAll source data tests passed successfully.")


if __name__ == "__main__":
    validate()
