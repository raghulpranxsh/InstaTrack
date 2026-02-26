from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ─── Message ──────────────────────────────────────────────────────────────────

class MessageIn(BaseModel):
    platform: str = "Instagram"
    sender_handle: str = "@customer"
    raw_text: str


class ExtractionResult(BaseModel):
    is_order: bool
    confidence: float
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    quantity: int = 1
    size: Optional[str] = None
    price: float = 0.0
    delivery_address: Optional[str] = None
    auto_reply: Optional[str] = None
    order_id: Optional[int] = None


# ─── Customer ─────────────────────────────────────────────────────────────────

class CustomerOut(BaseModel):
    id: int
    name: str
    handle: Optional[str]
    platform: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Order ────────────────────────────────────────────────────────────────────

class OrderOut(BaseModel):
    id: int
    customer_id: int
    product_name: str
    quantity: int
    size: Optional[str]
    price: float
    delivery_address: Optional[str]
    status: str
    platform: str
    raw_message: Optional[str]
    auto_reply: Optional[str]
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerOut] = None

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str


class OrdersResponse(BaseModel):
    orders: List[OrderOut]
    total: int


# ─── Analytics ────────────────────────────────────────────────────────────────

class MonthlySummary(BaseModel):
    year: int
    month: int
    total_orders: int
    total_revenue: float
    avg_order_value: float
    status_breakdown: dict
    top_products: List[dict]
    platform_breakdown: dict


class RevenueDataPoint(BaseModel):
    date: str
    revenue: float
    orders: int


# ─── Storage ─────────────────────────────────────────────────────────────────

class StorageFolderOut(BaseModel):
    id: int
    order_id: int
    path: str
    created_at: datetime
    order: Optional[OrderOut] = None

    class Config:
        from_attributes = True
