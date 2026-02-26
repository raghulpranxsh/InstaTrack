from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base
import enum


class OrderStatus(str, enum.Enum):
    RECEIVED = "Received"
    PACKED = "Packed"
    SHIPPED = "Shipped"
    DELIVERED = "Delivered"


class Platform(str, enum.Enum):
    INSTAGRAM = "Instagram"
    WHATSAPP = "WhatsApp"


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    handle = Column(String, nullable=True)  # Instagram or WhatsApp handle
    platform = Column(String, default="Instagram")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    orders = relationship("Order", back_populates="customer")
    messages = relationship("Message", back_populates="customer")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    size = Column(String, nullable=True)
    price = Column(Float, nullable=False, default=0.0)
    delivery_address = Column(String, nullable=True)
    status = Column(String, default=OrderStatus.RECEIVED)
    platform = Column(String, default="Instagram")
    raw_message = Column(String, nullable=True)
    auto_reply = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    customer = relationship("Customer", back_populates="orders")
    storage_folder = relationship("StorageFolder", back_populates="order", uselist=False)


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    platform = Column(String, default="Instagram")
    sender_handle = Column(String, nullable=True)
    raw_text = Column(String, nullable=False)
    is_order = Column(Boolean, default=False)
    confidence = Column(Float, default=0.0)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="messages")


class StorageFolder(Base):
    __tablename__ = "storage_folders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    path = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship("Order", back_populates="storage_folder")
