
from typing import Optional

from fastapi import HTTPException

from sqlalchemy import select, or_
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from app.models.product import Product
from app.models.category import Category

from app.schemas.product import (
    ProductCreate,
    ProductUpdate
)


class ProductService:

    def __init__(self, db: Session):
        self.db = db

    def get_all(
        self,
        search: str = "",
        category_id: Optional[int] = None
    ):
        query = (
            select(Product)
            .options(selectinload(Product.category))
            .order_by(Product.id)
        )

        search = search.strip()

        if search:
            query = query.where(
                or_(
                    Product.name.ilike(f"%{search}%"),
                    Product.sku.ilike(f"%{search}%")
                )
            )

        if category_id is not None:
            query = query.where(
                Product.category_id == category_id
            )

        return self.db.scalars(query).all()

    def get_by_id(self, product_id: int) -> Product:

        query = (
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.id == product_id)
        )

        product = self.db.scalars(query).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return product

    def validate_category(
        self,
        category_id: Optional[int]
    ):
        if category_id is None:
            return

        category = self.db.get(
            Category,
            category_id
        )

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    def create(self, data: ProductCreate) -> Product:

        self.validate_category(data.category_id)

        product = Product(**data.model_dump())

        self.db.add(product)

        return self._save(product)

    def update(
        self,
        product_id: int,
        data: ProductCreate
    ) -> Product:

        product = self.get_by_id(product_id)

        self.validate_category(data.category_id)

        for key, value in data.model_dump().items():
            setattr(product, key, value)

        return self._save(product)

    def patch(
        self,
        product_id: int,
        data: ProductUpdate
    ) -> Product:

        product = self.get_by_id(product_id)

        update_data = data.model_dump(
            exclude_unset=True
        )

        for field in ["name", "price", "stock"]:
            if (
                field in update_data
                and update_data[field] is None
            ):
                raise HTTPException(
                    status_code=422,
                    detail=f"{field} cannot be null"
                )

        if "category_id" in update_data:
            self.validate_category(
                update_data["category_id"]
            )

        for key, value in update_data.items():
            setattr(product, key, value)

        return self._save(product)

    def delete(self, product_id: int):

        product = self.get_by_id(product_id)

        self.db.delete(product)

        self._commit()

    def _commit(self):

        try:
            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Database constraint conflict"
            )

    def _save(self, product: Product) -> Product:

        self._commit()

        self.db.refresh(product)

        return self.get_by_id(product.id)
