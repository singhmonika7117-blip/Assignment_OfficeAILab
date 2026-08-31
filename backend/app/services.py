
from datetime import datetime
import requests
from .database import get_connection

def seed_sample_data():
    conn = get_connection()
    # Do not overwrite an existing dataset.
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    if count:
        conn.close()
        return

    products = [
        ("P101", "Laptop", "Electronics", 800, "USD"),
        ("P102", "Headphones", "Electronics", 120, "USD"),
        ("P103", "T-Shirt", "Clothing", 35, "USD"),
        ("P104", "Backpack", "Accessories", 60, "USD"),
        ("P105", "Smart Watch", "Electronics", 180, "USD"),
    ]
    orders = [
        ("O1001", "2026-08-01", "Aarav", "USD"),
        ("O1002", "2026-08-05", "Diya", "USD"),
        ("O1003", "2026-08-10", "Kabir", "USD"),
        ("O1004", "2026-08-15", "Meera", "USD"),
        ("O1005", "2026-08-20", "Riya", "USD"),
    ]
    items = [
        ("O1001", "P101", 1, 800),
        ("O1001", "P104", 2, 60),
        ("O1002", "P102", 2, 120),
        ("O1003", "P103", 3, 35),
        ("O1003", "P105", 1, 180),
        ("O1004", "P101", 1, 800),
        ("O1004", "P103", 2, 35),
        ("O1005", "P104", 1, 60),
        ("O1005", "P105", 2, 180),
    ]
    shipments = [
        ("O1001", "2026-08-02", "2026-08-05", "2026-08-04", "Delivered"),
        ("O1002", "2026-08-06", "2026-08-09", "2026-08-12", "Delayed"),
        ("O1003", "2026-08-11", "2026-08-15", "2026-08-15", "Delivered"),
        ("O1004", "2026-08-16", "2026-08-20", "2026-08-22", "Delayed"),
        ("O1005", "2026-08-21", "2026-08-25", "2026-08-24", "Delivered"),
    ]
    conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
    conn.executemany(
        "INSERT INTO order_items(order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
        items
    )
    conn.executemany("INSERT INTO shipments VALUES (?, ?, ?, ?, ?)", shipments)
    conn.commit()
    conn.close()

def ingest_orders(rows):
    conn = get_connection()
    for r in rows:
        conn.execute(
            """INSERT OR REPLACE INTO orders(order_id, order_date, customer_name, currency)
               VALUES (?, ?, ?, ?)""",
            (r["order_id"], r["order_date"], r["customer_name"], r["currency"])
        )
        conn.execute("DELETE FROM order_items WHERE order_id = ?", (r["order_id"],))
    seen = set()
    for r in rows:
        key = (r["order_id"], r["product_id"])
        if key in seen:
            continue
        seen.add(key)
        conn.execute(
            """INSERT INTO order_items(order_id, product_id, quantity, unit_price)
               VALUES (?, ?, ?, ?)""",
            (r["order_id"], r["product_id"], r["quantity"], r["unit_price"])
        )
    conn.commit()
    conn.close()

def ingest_products(rows):
    conn = get_connection()
    conn.executemany(
        """INSERT OR REPLACE INTO products(product_id, product_name, category, price, currency)
           VALUES (?, ?, ?, ?, ?)""",
        [(r["product_id"], r["product_name"], r["category"], r["price"], r["currency"]) for r in rows]
    )
    conn.commit()
    conn.close()

def ingest_shipments(rows):
    conn = get_connection()
    conn.executemany(
        """INSERT OR REPLACE INTO shipments(order_id, shipped_date, expected_delivery, delivered_date, status)
           VALUES (?, ?, ?, ?, ?)""",
        [(r["order_id"], r["shipped_date"], r["expected_delivery"], r["delivered_date"], r["status"]) for r in rows]
    )
    conn.commit()
    conn.close()

def get_exchange_rate(source: str, target: str):
    source = source.upper()
    target = target.upper()
    if source == target:
        return 1.0
    try:
        response = requests.get(
            "https://api.frankfurter.app/latest",
            params={"from": source, "to": target},
            timeout=5
        )
        response.raise_for_status()
        return float(response.json()["rates"][target])
    except Exception:
        # Keep analytics usable if the external service is temporarily unavailable.
        return 1.0

def analytics_summary(start_date=None, end_date=None, category=None, delivery_status=None, target_currency="INR"):
    conn = get_connection()
    rows = conn.execute("""
        SELECT
            o.order_id, o.order_date, o.currency,
            oi.product_id, oi.quantity, oi.unit_price,
            p.product_name, p.category,
            s.expected_delivery, s.delivered_date, s.status
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN shipments s ON o.order_id = s.order_id
        ORDER BY o.order_date
    """).fetchall()
    conn.close()

    data = [dict(r) for r in rows]

    if start_date:
        data = [r for r in data if r["order_date"] >= start_date]
    if end_date:
        data = [r for r in data if r["order_date"] <= end_date]
    if category and category.lower() != "all":
        data = [r for r in data if (r["category"] or "Unknown").lower() == category.lower()]
    if delivery_status and delivery_status.lower() != "all":
        data = [r for r in data if (r["status"] or "Unknown").lower() == delivery_status.lower()]

    # Currency conversion is cached per source currency for this request.
    rate_cache = {}
    for r in data:
        source = r["currency"] or "USD"
        if source not in rate_cache:
            rate_cache[source] = get_exchange_rate(source, target_currency)
        r["converted_value"] = r["quantity"] * r["unit_price"] * rate_cache[source]

    order_totals = {}
    order_meta = {}
    for r in data:
        oid = r["order_id"]
        order_totals[oid] = order_totals.get(oid, 0) + r["converted_value"]
        order_meta[oid] = r

    delayed = set()
    for oid, r in order_meta.items():
        if (r.get("status") or "").lower() == "delayed":
            delayed.add(oid)
            continue
        expected = r.get("expected_delivery")
        delivered = r.get("delivered_date")
        if expected and delivered:
            try:
                if datetime.fromisoformat(delivered) > datetime.fromisoformat(expected):
                    delayed.add(oid)
            except ValueError:
                pass

    revenue_by_category = {}
    revenue_by_month = {}
    delivery_counts = {"Delivered": 0, "Delayed": 0, "In Transit": 0, "Unknown": 0}
    orders_by_month = {}

    for oid, total in order_totals.items():
        r = order_meta[oid]
        month = r["order_date"][:7]
        revenue_by_month[month] = revenue_by_month.get(month, 0) + total
        orders_by_month[month] = orders_by_month.get(month, 0) + 1
        if oid in delayed:
            delivery_counts["Delayed"] += 1
        else:
            status = r.get("status") or "Unknown"
            delivery_counts[status] = delivery_counts.get(status, 0) + 1

    for r in data:
        category_name = r["category"] or "Unknown"
        revenue_by_category[category_name] = revenue_by_category.get(category_name, 0) + r["converted_value"]

    return {
        "currency": target_currency,
        "totalOrders": len(order_totals),
        "totalRevenue": round(sum(order_totals.values()), 2),
        "delayedOrders": len(delayed),
        "revenueTrend": [
            {"month": k, "revenue": round(revenue_by_month[k], 2), "orders": orders_by_month.get(k, 0)}
            for k in sorted(revenue_by_month)
        ],
        "categoryRevenue": [
            {"category": k, "revenue": round(v, 2)}
            for k, v in sorted(revenue_by_category.items(), key=lambda x: x[1], reverse=True)
        ],
        "deliveryPerformance": [
            {"status": k, "orders": v}
            for k, v in delivery_counts.items()
            if v > 0
        ],
    }
