from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.product import Product
from app.models.user import User
from app.schemas.dashboard import DashboardStats

LOW_STOCK_THRESHOLD = 10


def get_dashboard_stats(
    db: Session,
    low_stock_threshold: int = LOW_STOCK_THRESHOLD,
) -> DashboardStats:
    total_products = db.scalar(select(func.count(Product.id))) or 0
    total_categories = db.scalar(select(func.count(Category.id))) or 0
    total_users = db.scalar(select(func.count(User.id))) or 0

    total_stock = db.scalar(select(func.coalesce(func.sum(Product.stock), 0))) or 0

    low_stock_products = (
        db.scalar(
            select(func.count(Product.id)).where(
                Product.stock <= low_stock_threshold
            )
        )
        or 0
    )

    inventory_value = db.scalar(
        select(
            func.coalesce(
                func.sum(Product.price * Product.stock),
                Decimal("0.00"),
            )
        )
    ) or Decimal("0.00")

    return DashboardStats(
        total_products=total_products,
        total_categories=total_categories,
        total_users=total_users,
        total_stock=int(total_stock),
        low_stock_products=low_stock_products,
        inventory_value=Decimal(inventory_value).quantize(Decimal("0.01")),
    )