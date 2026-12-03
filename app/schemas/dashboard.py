from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_products: int
    total_categories: int
    total_users: int
    total_stock: int
    low_stock_products: int
    inventory_value: Decimal