"""
Analytics module: monthly summaries and revenue time-series data.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from backend.models import Order, Customer
from datetime import date, timedelta
from collections import defaultdict


def monthly_summary(db: Session, year: int, month: int) -> dict:
    orders = (
        db.query(Order)
        .filter(
            extract("year", Order.created_at) == year,
            extract("month", Order.created_at) == month,
        )
        .all()
    )

    total_orders = len(orders)
    total_revenue = sum(o.price * o.quantity for o in orders)
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders else 0

    status_breakdown: dict = defaultdict(int)
    product_counts: dict = defaultdict(lambda: {"count": 0, "revenue": 0.0})
    platform_breakdown: dict = defaultdict(int)

    for o in orders:
        status_breakdown[o.status] += 1
        product_counts[o.product_name]["count"] += o.quantity
        product_counts[o.product_name]["revenue"] += o.price * o.quantity
        platform_breakdown[o.platform] += 1

    top_products = sorted(
        [{"name": k, **v} for k, v in product_counts.items()],
        key=lambda x: x["count"],
        reverse=True,
    )[:5]

    return {
        "year": year,
        "month": month,
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "avg_order_value": avg_order_value,
        "status_breakdown": dict(status_breakdown),
        "top_products": top_products,
        "platform_breakdown": dict(platform_breakdown),
    }


def revenue_by_day(db: Session, year: int, month: int) -> list:
    orders = (
        db.query(Order)
        .filter(
            extract("year", Order.created_at) == year,
            extract("month", Order.created_at) == month,
        )
        .all()
    )

    day_data: dict = defaultdict(lambda: {"revenue": 0.0, "orders": 0})
    for o in orders:
        day_str = o.created_at.strftime("%Y-%m-%d")
        day_data[day_str]["revenue"] += o.price * o.quantity
        day_data[day_str]["orders"] += 1

    # Fill in all days of the month
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)

    result = []
    current = date(year, month, 1)
    while current < next_month:
        day_str = current.strftime("%Y-%m-%d")
        entry = day_data.get(day_str, {"revenue": 0.0, "orders": 0})
        result.append({
            "date": day_str,
            "revenue": round(entry["revenue"], 2),
            "orders": entry["orders"],
        })
        current += timedelta(days=1)

    return result


def dashboard_kpis(db: Session) -> dict:
    from datetime import datetime
    today = datetime.now().date()

    # Today's orders
    today_orders = (
        db.query(Order)
        .filter(func.date(Order.created_at) == today)
        .count()
    )

    # This month's revenue
    this_year = today.year
    this_month = today.month
    month_orders = (
        db.query(Order)
        .filter(
            extract("year", Order.created_at) == this_year,
            extract("month", Order.created_at) == this_month,
        )
        .all()
    )
    monthly_revenue = sum(o.price * o.quantity for o in month_orders)

    # Pending (Received + Packed)
    pending = db.query(Order).filter(Order.status.in_(["Received", "Packed"])).count()

    # Delivered this month
    delivered = db.query(Order).filter(
        Order.status == "Delivered",
        extract("year", Order.created_at) == this_year,
        extract("month", Order.created_at) == this_month,
    ).count()
    total_m = len(month_orders)
    delivery_rate = round((delivered / total_m * 100), 1) if total_m else 0

    # Total customers
    total_customers = db.query(Customer).count()

    return {
        "today_orders": today_orders,
        "monthly_revenue": round(monthly_revenue, 2),
        "pending_orders": pending,
        "delivery_rate": delivery_rate,
        "total_customers": total_customers,
        "month_total_orders": total_m,
    }
