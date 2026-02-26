"""
Simulated Google Drive storage manager.
Creates logical folder records per order in the database.
"""
from sqlalchemy.orm import Session
from backend.models import StorageFolder, Order
from datetime import datetime


def create_order_folder(db: Session, order: Order) -> StorageFolder:
    year = order.created_at.year
    month = order.created_at.strftime("%B")

    # Sanitize customer name for path
    customer_name = "unknown"
    if order.customer:
        customer_name = order.customer.name.replace(" ", "_")

    product_slug = order.product_name.replace(" ", "_")[:20]
    path = f"InstaTrack Drive/Orders/{year}/{month}/#{order.id:04d}_{customer_name}_{product_slug}"

    folder = StorageFolder(order_id=order.id, path=path)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return folder


def get_all_folders(db: Session) -> list:
    folders = (
        db.query(StorageFolder)
        .join(Order)
        .order_by(StorageFolder.created_at.desc())
        .all()
    )
    return folders
