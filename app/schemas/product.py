from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from app.schemas.category import CategorySummary


class ProductBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100
    )

    sku: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    description: Optional[str] = None

    price: Decimal = Field(
        ...,
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    stock: int = Field(
        default=0,
        ge=0
    )

    category_id: Optional[int] = Field(
        default=None,
        gt=0
    )


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    sku: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    description: Optional[str] = None

    price: Optional[Decimal] = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    stock: Optional[int] = Field(
        default=None,
        ge=0
    )

    category_id: Optional[int] = Field(
        default=None,
        gt=0
    )


class ProductResponse(ProductBase):
    id: int

    category: Optional[CategorySummary] = None

    model_config = ConfigDict(
        from_attributes=True
    )