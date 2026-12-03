from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Integer,
    String,
    Text,
    Numeric,
    ForeignKey
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    sku: Mapped[Optional[str]] = mapped_column(
        String(50),
        unique=True,
        nullable=True
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    stock: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey(
            "categories.id",
            name="fk_products_category_id",
            ondelete="SET NULL"
        ),
        nullable=True,
        index=True
    )

    category: Mapped[Optional["Category"]] = relationship(
        "Category",
        back_populates="products"
    )