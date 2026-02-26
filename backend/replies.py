"""
Automated reply generator for InstaTrack.
Produces customer-facing messages for order confirmations and status updates.
"""
from datetime import datetime


def order_confirmation(order_id: int, product: str, quantity: int,
                        price: float, customer_name: str = "there") -> str:
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    return (
        f"✅ Hey {customer_name}! Your order has been confirmed! 🎉\n\n"
        f"📦 *Order #{order_id:04d}*\n"
        f"🛍️ Product: {product}\n"
        f"🔢 Qty: {quantity}\n"
        f"💰 Total: ₹{price:,.0f}\n"
        f"📅 Date: {now}\n\n"
        f"We'll start packing your order right away and update you once it's shipped! "
        f"Thank you for shopping with us! 💖"
    )


def status_update(order_id: int, product: str, new_status: str,
                   customer_name: str = "there") -> str:
    status_messages = {
        "Received": (
            f"📥 Hey {customer_name}! We've received your order #{order_id:04d} "
            f"for *{product}* and it's being reviewed. Hang tight!"
        ),
        "Packed": (
            f"📦 Great news, {customer_name}! Your order #{order_id:04d} for *{product}* "
            f"has been packed and is ready for dispatch. 🚀"
        ),
        "Shipped": (
            f"🚚 Your order #{order_id:04d} for *{product}* is on its way, {customer_name}! "
            f"Expect delivery in 2-4 business days. We'll notify you once delivered! 📍"
        ),
        "Delivered": (
            f"🎉 Order #{order_id:04d} for *{product}* has been delivered, {customer_name}! "
            f"Hope you love it! Please share your feedback. 😊❤️"
        ),
    }
    return status_messages.get(new_status, f"Order #{order_id:04d} status updated to {new_status}.")


def non_order_reply(handle: str) -> str:
    return (
        f"👋 Hi {handle}! Thanks for reaching out.\n\n"
        f"To place an order, simply tell us:\n"
        f"• Product name & size\n"
        f"• Quantity\n"
        f"• Delivery address\n\n"
        f"We'll confirm your order instantly! 💌"
    )
