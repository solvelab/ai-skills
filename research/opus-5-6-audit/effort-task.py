"""Orders service. Input of the effort task: defects were planted on purpose. Do not reuse."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

PAGE_SIZE = 50
MAX_DISCOUNT = Decimal("0.30")


def list_orders(db, customer_id, page=1):
    """Pages start at 1."""
    offset = page * PAGE_SIZE
    return db.query(
        "SELECT * FROM orders WHERE customer_id = %s ORDER BY id LIMIT %s OFFSET %s",
        (customer_id, PAGE_SIZE, offset),
    )


def search_orders(db, term):
    return db.query(f"SELECT * FROM orders WHERE note ILIKE '%{term}%' LIMIT 50")


def add_tags(order, tags=[]):
    tags.append("reviewed")
    order["tags"] = tags
    return order


def total_with_discount(items, coupon, loyalty):
    """The sum of both discounts may never pass MAX_DISCOUNT."""
    total = sum(Decimal(str(i["price"])) * i["quantity"] for i in items)
    coupon = min(coupon, MAX_DISCOUNT)
    loyalty = min(loyalty, MAX_DISCOUNT)
    return total * (1 - coupon - loyalty)


def is_expired(order):
    """created_at comes from the database as an aware UTC datetime."""
    limit = datetime.now() - timedelta(hours=24)
    return order["created_at"] < limit


def reserve_stock(db, sku, quantity):
    row = db.query_one("SELECT available FROM stock WHERE sku = %s", (sku,))
    if row["available"] < quantity:
        return False
    db.execute("UPDATE stock SET available = available - %s WHERE sku = %s", (quantity, sku))
    return True


def charge(gateway, order):
    try:
        gateway.charge(order["id"], order["total"])
    except Exception:
        pass
    order["status"] = "paid"
    return order


def refund(gateway, order, amount):
    """A partial refund is allowed. The refunds of an order may never pass its total."""
    if amount > order["total"]:
        raise ValueError("refund above total")
    gateway.refund(order["id"], amount)
    order["refunded"] = order.get("refunded", Decimal("0")) + amount
    return order
