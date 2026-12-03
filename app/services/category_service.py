
from fastapi import HTTPException
from typing import Optional
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate

from sqlalchemy.orm import selectinload
from app.models.product import Product

class CategoryService:

    def __init__(self, db: Session):
        self.db = db

    def get_all(
        self,
        search: str = "",
        is_active: Optional[bool] = None
    ):
        query = select(Category).order_by(Category.id)

        search = search.strip()

        if search:
            query = query.where(
                or_(
                    Category.name.ilike(f"%{search}%"),
                    Category.slug.ilike(f"%{search}%")
                )
            )

        if is_active is not None:
            query = query.where(
                Category.is_active == is_active
            )

        return self.db.scalars(query).all()

    def get_products_by_slug(self, slug: str):

        category = self.get_by_slug(slug)

        query = (
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.category_id == category.id)
            .order_by(Product.id)
        )

        return self.db.scalars(query).all()

    def get_by_id(self, category_id: int) -> Category:
        category = self.db.get(Category, category_id)

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

        return category

    def get_by_slug(self, slug: str) -> Category:

        query = select(Category).where(
            Category.slug == slug
        )

        category = self.db.scalars(query).first()

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

        return category

    def create(self, data: CategoryCreate) -> Category:
        category = Category(**data.model_dump())

        self.db.add(category)

        return self._save(category)

    def update(
        self,
        category_id: int,
        data: CategoryUpdate
    ) -> Category:

        category = self.get_by_id(category_id)

        for key, value in data.model_dump().items():
            setattr(category, key, value)

        return self._save(category)

    def patch(
        self,
        category_id: int,
        data: CategoryUpdate
    ) -> Category:

        category = self.get_by_id(category_id)

        update_data = data.model_dump(
            exclude_unset=True
        )

        for field in ["name", "slug", "is_active"]:
            if field in update_data and update_data[field] is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{field} cannot be null"
                )

        for key, value in update_data.items():
            setattr(category, key, value)

        return self._save(category)

    def delete(self, category_id: int) -> None:
        category = self.get_by_id(category_id)

        self.db.delete(category)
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

    def _save(self, category: Category) -> Category:
        self._commit()
        self.db.refresh(category)

        return category
