
import csv
import io
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any

def clean_text(value):
    if value is None:
        return None
    value = str(value).strip()
    return value if value else None

def to_int(value, default=0):
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return default

def to_float(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return default

def normalize_category(value):
    value = clean_text(value) or "Unknown"
    mapping = {
        "electronics": "Electronics",
        "electronic": "Electronics",
        "clothing": "Clothing",
        "apparel": "Clothing",
        "accessories": "Accessories",
        "accessory": "Accessories",
    }
    return mapping.get(value.lower(), value.title())

def normalize_status(value):
    value = (clean_text(value) or "").lower()
    if value in {"delayed", "late"}:
        return "Delayed"
    if value in {"delivered", "on time", "ontime"}:
        return "Delivered"
    if value in {"pending", "in transit", "transit"}:
        return "In Transit"
    return value.title() if value else "Unknown"

def parse_json_orders(raw: bytes):
    data = json.loads(raw.decode("utf-8"))
    orders = data.get("orders", data if isinstance(data, list) else [data])
    normalized = []

    for order in orders:
        order_id = clean_text(order.get("orderId") or order.get("order_id") or order.get("id"))
        if not order_id:
            continue

        items = order.get("items", [])
        for item in items:
            normalized.append({
                "order_id": order_id,
                "order_date": clean_text(order.get("orderDate") or order.get("order_date")) or datetime.now().date().isoformat(),
                "customer_name": clean_text(order.get("customer") or order.get("customerName")),
                "currency": clean_text(order.get("currency")) or "USD",
                "product_id": clean_text(item.get("productId") or item.get("product_id")),
                "quantity": to_int(item.get("quantity")),
                "unit_price": to_float(item.get("price") or item.get("unitPrice")),
            })
    return normalized

def parse_xml_shipments(raw: bytes):
    root = ET.fromstring(raw.decode("utf-8"))
    rows = []
    for node in root.findall(".//shipment"):
        def text(*names):
            for name in names:
                child = node.find(name)
                if child is not None and child.text:
                    return child.text.strip()
            return None
        order_id = text("orderId", "order_id", "id")
        if order_id:
            rows.append({
                "order_id": order_id,
                "shipped_date": text("shippedDate", "shipped_date"),
                "expected_delivery": text("expectedDelivery", "expected_delivery"),
                "delivered_date": text("deliveredDate", "delivered_date"),
                "status": normalize_status(text("status"))
            })
    return rows

def parse_csv_products(raw: bytes):
    decoded = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))
    rows = []
    for row in reader:
        product_id = clean_text(row.get("productId") or row.get("product_id") or row.get("id"))
        if not product_id:
            continue
        rows.append({
            "product_id": product_id,
            "product_name": clean_text(row.get("productName") or row.get("product_name") or row.get("name")) or "Unknown Product",
            "category": normalize_category(row.get("category")),
            "price": to_float(row.get("price")),
            "currency": clean_text(row.get("currency")) or "USD"
        })
    return rows
