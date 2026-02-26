"""
FastAPI main application — InstaTrack Social Commerce Management System.
Serves both the REST API and the static frontend.
"""
import os
from dotenv import load_dotenv

# Auto-load .env file so keys persist across sessions
load_dotenv()
from fastapi import FastAPI, Depends, HTTPException, Query, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from backend.database import engine, get_db, Base
from backend import models, schemas
from backend.extractor import extract_order
from backend import analytics as analytics_module
from backend import replies, storage as storage_module
from backend.seed import seed_database
from backend.google_integrations import append_order_to_sheet, create_order_drive_folder

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="InstaTrack API", version="1.0.0")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


# ─── Message Processing ───────────────────────────────────────────────────────

def handle_incoming_message(platform: str, sender_handle: str, raw_text: str, db: Session) -> schemas.ExtractionResult:
    extracted = extract_order(raw_text)

    if not extracted.is_order:
        reply = replies.non_order_reply(sender_handle)
        # Save non-order message
        message = models.Message(
            platform=platform,
            sender_handle=sender_handle,
            raw_text=raw_text,
            is_order=False,
            confidence=extracted.confidence,
        )
        db.add(message)
        db.commit()
        return schemas.ExtractionResult(
            is_order=False,
            confidence=extracted.confidence,
            auto_reply=reply,
        )

    # Find or create customer
    handle = sender_handle.lstrip("@")
    customer_name = extracted.customer_name or handle.replace("_", " ").title()
    customer = db.query(models.Customer).filter(
        models.Customer.handle == sender_handle,
        models.Customer.platform == platform,
    ).first()
    if not customer:
        customer = models.Customer(
            name=customer_name,
            handle=sender_handle,
            platform=platform,
        )
        db.add(customer)
        db.flush()

    # Create order
    order = models.Order(
        customer_id=customer.id,
        product_name=extracted.product_name or "Unknown Product",
        quantity=extracted.quantity,
        size=extracted.size,
        price=extracted.price,
        delivery_address=extracted.delivery_address,
        status=models.OrderStatus.RECEIVED,
        platform=platform,
        raw_message=raw_text,
    )
    db.add(order)
    db.flush()

    # Generate auto-reply
    reply = replies.order_confirmation(
        order_id=order.id,
        product=order.product_name,
        quantity=order.quantity,
        price=order.price,
        customer_name=customer_name,
    )
    order.auto_reply = reply

    # Create storage folder
    db.refresh(order)
    order.customer = customer
    storage_module.create_order_folder(db, order)

    # Save message record
    message = models.Message(
        customer_id=customer.id,
        platform=platform,
        sender_handle=sender_handle,
        raw_text=raw_text,
        is_order=True,
        confidence=extracted.confidence,
        order_id=order.id,
    )
    db.add(message)
    db.commit()
    db.refresh(order)

    # --- Google Integrations ---
    # Append to Sheets
    sheet_data = {
        'date': order.created_at.strftime("%Y-%m-%d") if order.created_at else datetime.now().strftime("%Y-%m-%d"),
        'time': order.created_at.strftime("%H:%M:%S") if order.created_at else datetime.now().strftime("%H:%M:%S"),
        'customer': customer_name,
        'product': order.product_name,
        'quantity': order.quantity,
        'size': order.size or "N/A",
        'amount': order.price,
        'platform': platform,
        'status': order.status
    }
    append_order_to_sheet(sheet_data)

    # Create Drive Folder
    order_json_data = {
        "order_id": order.id,
        "customer": {
            "name": customer_name,
            "handle": sender_handle,
            "platform": platform
        },
        "items": [
            {
                "product_name": order.product_name,
                "quantity": order.quantity,
                "size": order.size,
                "price": order.price
            }
        ],
        "delivery_address": order.delivery_address,
        "raw_message": raw_text
    }
    create_order_drive_folder(order.id, order_json_data)

    return schemas.ExtractionResult(
        is_order=True,
        confidence=extracted.confidence,
        customer_name=customer_name,
        product_name=order.product_name,
        quantity=order.quantity,
        size=order.size,
        price=order.price,
        delivery_address=order.delivery_address,
        auto_reply=reply,
        order_id=order.id,
    )


@app.post("/api/messages/process", response_model=schemas.ExtractionResult)
def process_message(msg: schemas.MessageIn, db: Session = Depends(get_db)):
    return handle_incoming_message(msg.platform, msg.sender_handle, msg.raw_text, db)


# ─── Webhooks ─────────────────────────────────────────────────────────────────

META_VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "instatrack_secret_token")

@app.get("/api/webhooks/meta")
def verify_meta_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
):
    """
    Verify the webhook subscription with Meta.
    """
    if hub_mode == "subscribe" and hub_verify_token == META_VERIFY_TOKEN:
        return Response(content=hub_challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/api/webhooks/meta")
async def handle_meta_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Handle incoming webhook events from Instagram and WhatsApp.
    """
    payload = await request.json()
    object_type = payload.get("object")
    
    if object_type == "whatsapp_business_account":
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                if "messages" in value:
                    for msg in value["messages"]:
                        sender_handle = msg.get("from")
                        raw_text = msg.get("text", {}).get("body", "")
                        if raw_text and sender_handle:
                            handle_incoming_message("WhatsApp", sender_handle, raw_text, db)

    elif object_type in ["instagram", "page"]:
        for entry in payload.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                sender_handle = messaging_event.get("sender", {}).get("id")
                raw_text = messaging_event.get("message", {}).get("text", "")
                if raw_text and sender_handle:
                    handle_incoming_message("Instagram", sender_handle, raw_text, db)
                    
    # Meta requires a 200 OK response to acknowledge receipt
    return Response(content="success", status_code=200)


# ─── Orders ───────────────────────────────────────────────────────────────────

@app.get("/api/orders", response_model=schemas.OrdersResponse)
def list_orders(
    status: Optional[str] = None,
    platform: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    query = db.query(models.Order)
    if status:
        query = query.filter(models.Order.status == status)
    if platform:
        query = query.filter(models.Order.platform == platform)
    total = query.count()
    orders = query.order_by(models.Order.created_at.desc()).offset(skip).limit(limit).all()
    return {"orders": orders, "total": total}


@app.get("/api/orders/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.patch("/api/orders/{order_id}/status")
def update_status(order_id: int, body: schemas.OrderStatusUpdate, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    valid = [s.value for s in models.OrderStatus]
    if body.status not in valid:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid}")
    order.status = body.status
    customer_name = order.customer.name if order.customer else "there"
    order.auto_reply = replies.status_update(
        order_id=order.id,
        product=order.product_name,
        new_status=body.status,
        customer_name=customer_name,
    )
    db.commit()
    db.refresh(order)
    return {"message": "Status updated", "order_id": order_id, "new_status": body.status}


# ─── Analytics ────────────────────────────────────────────────────────────────

@app.get("/api/analytics/kpis")
def kpis(db: Session = Depends(get_db)):
    return analytics_module.dashboard_kpis(db)


@app.get("/api/analytics/monthly")
def monthly(
    year: int = Query(default=datetime.now().year),
    month: int = Query(default=datetime.now().month),
    db: Session = Depends(get_db),
):
    return analytics_module.monthly_summary(db, year, month)


@app.get("/api/analytics/revenue")
def revenue(
    year: int = Query(default=datetime.now().year),
    month: int = Query(default=datetime.now().month),
    db: Session = Depends(get_db),
):
    return analytics_module.revenue_by_day(db, year, month)


# ─── Storage ──────────────────────────────────────────────────────────────────

@app.get("/api/storage")
def list_folders(db: Session = Depends(get_db)):
    folders = storage_module.get_all_folders(db)
    result = []
    for f in folders:
        result.append({
            "id": f.id,
            "order_id": f.order_id,
            "path": f.path,
            "created_at": f.created_at.isoformat() if f.created_at else None,
            "customer": f.order.customer.name if f.order and f.order.customer else "Unknown",
            "product": f.order.product_name if f.order else "Unknown",
            "status": f.order.status if f.order else "Unknown",
        })
    return result


# ─── Seed ─────────────────────────────────────────────────────────────────────

@app.post("/api/seed")
def seed(db: Session = Depends(get_db)):
    count = seed_database(db)
    return {"message": f"Seeded {count} orders successfully"}


# ─── Static Frontend ──────────────────────────────────────────────────────────

app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
