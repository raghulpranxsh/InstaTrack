"""
Seed script: populates the database with realistic sample orders
spanning the last 3 months.
"""
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.models import Customer, Order, OrderStatus, StorageFolder


SAMPLE_CUSTOMERS = [
    ("Priya Sharma", "@priya_styles", "Instagram"),
    ("Meera Nair", "@meera.fashion", "Instagram"),
    ("Aisha Khan", "+919876543210", "WhatsApp"),
    ("Ritu Patel", "@ritu_boutique", "Instagram"),
    ("Sunita Verma", "+919812345678", "WhatsApp"),
    ("Divya Menon", "@divya_looks", "Instagram"),
    ("Kavya Reddy", "+919898765432", "WhatsApp"),
    ("Anjali Singh", "@anjali.trendy", "Instagram"),
    ("Pooja Gupta", "+919123456789", "WhatsApp"),
    ("Lakshmi Iyer", "@lk_fashion", "Instagram"),
    ("Sneha Joshi", "@sneha_styles", "Instagram"),
    ("Deepa Rao", "+919654321098", "WhatsApp"),
]

SAMPLE_PRODUCTS = [
    ("Floral Kurti", 449, "M"),
    ("Silk Saree", 1299, None),
    ("Cotton Dress", 599, "L"),
    ("Denim Jeans", 799, "32"),
    ("Embroidered Blouse", 349, "S"),
    ("Palazzo Pants", 499, "XL"),
    ("Anarkali Suit", 999, "M"),
    ("Printed Tshirt", 299, "L"),
    ("Chanderi Dupatta", 349, None),
    ("Lehenga Set", 2499, None),
    ("Casual Hoodie", 699, "XL"),
    ("Handbag", 849, None),
    ("Ethnic Earrings", 199, None),
    ("Floral Skirt", 449, "S"),
    ("Yoga Pants", 499, "M"),
]

ADDRESSES = [
    "12, MG Road, Bangalore 560001",
    "45, Anna Nagar, Chennai 600040",
    "8/2 Linking Road, Mumbai 400050",
    "Plot 22, Banjara Hills, Hyderabad 500034",
    "3rd Cross, JP Nagar, Bangalore 560078",
    "Flat 5B, Powai Lake Drive, Mumbai 400076",
    "Near Golden Temple, Amritsar 143001",
    "Block C-12, Dwarka Sector 7, Delhi 110075",
    "14 Park Street, Kolkata 700016",
    "22, Residency Road, Jaipur 302001",
]

STATUSES = [
    OrderStatus.RECEIVED, OrderStatus.RECEIVED,
    OrderStatus.PACKED, OrderStatus.PACKED,
    OrderStatus.SHIPPED, OrderStatus.SHIPPED,
    OrderStatus.DELIVERED, OrderStatus.DELIVERED, OrderStatus.DELIVERED,
]

SAMPLE_MESSAGES = [
    "Hi! I want to order the floral kurti in size M. Please deliver to 12 MG Road Bangalore. Price ₹449.",
    "Can I get 2 cotton dresses in L size? My address is 45 Anna Nagar Chennai 600040.",
    "I'd like to purchase the silk saree. Cost 1299 rupees. Deliver to 8/2 Linking Road Mumbai.",
    "Please send 1 palazzo pants XL. Address: Plot 22 Banjara Hills Hyderabad.",
    "Interested in the Anarkali suit M size. How much? My name is Priya and I'll pay Rs 999.",
]


def seed_database(db: Session) -> int:
    # Clear existing seeded data only if empty
    existing = db.query(Order).count()
    if existing > 0:
        return existing

    created_orders = 0
    now = datetime.now()

    for i, (name, handle, platform) in enumerate(SAMPLE_CUSTOMERS):
        customer = Customer(name=name, handle=handle, platform=platform)
        db.add(customer)
        db.flush()

        # 2–4 orders per customer
        num_orders = random.randint(2, 4)
        for j in range(num_orders):
            product_name, price, size = random.choice(SAMPLE_PRODUCTS)
            quantity = random.randint(1, 3)
            status = random.choice(STATUSES)
            address = random.choice(ADDRESSES)

            # Spread orders over last 3 months
            days_ago = random.randint(0, 90)
            order_date = now - timedelta(days=days_ago)

            msg_text = random.choice(SAMPLE_MESSAGES)

            order = Order(
                customer_id=customer.id,
                product_name=product_name,
                quantity=quantity,
                size=size,
                price=price,
                delivery_address=address,
                status=status,
                platform=platform,
                raw_message=msg_text,
                auto_reply=f"✅ Order confirmed for {product_name}! We'll notify you on updates.",
                created_at=order_date,
                updated_at=order_date,
            )
            db.add(order)
            db.flush()

            # Storage folder
            month_name = order_date.strftime("%B")
            year = order_date.year
            cname = name.replace(" ", "_")
            product_slug = product_name.replace(" ", "_")[:15]
            folder_path = f"InstaTrack Drive/Orders/{year}/{month_name}/#{order.id:04d}_{cname}_{product_slug}"
            folder = StorageFolder(order_id=order.id, path=folder_path, created_at=order_date)
            db.add(folder)

            created_orders += 1

    db.commit()
    return created_orders
