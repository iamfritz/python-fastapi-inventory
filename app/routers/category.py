
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from typing import Optional


from app.dependencies import get_db
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse
)
from app.services.category_service import CategoryService
from app.schemas.product import ProductResponse

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


def get_category_service(
    db: Session = Depends(get_db)
) -> CategoryService:
    return CategoryService(db)


@router.get("", response_model=list[CategoryResponse])
def get_categories(
    search: str = "",
    is_active: Optional[bool] = None,
    service: CategoryService = Depends(get_category_service)
):
    return service.get_all(
        search=search,
        is_active=is_active
    )


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    service: CategoryService = Depends(get_category_service)
):
    return service.get_by_id(category_id)

@router.get(
    "/slug/{slug}",
    response_model=CategoryResponse
)
def get_category_by_slug(
    slug: str,
    service: CategoryService = Depends(get_category_service)
):
    return service.get_by_slug(slug)

@router.get(
    "/slug/{slug}/products",
    response_model=list[ProductResponse]
)
def get_category_products(
    slug: str,
    service: CategoryService = Depends(
        get_category_service
    )
):
    return service.get_products_by_slug(slug)

@router.post("", response_model=CategoryResponse, status_code=201)
def create_category(
    data: CategoryCreate,
    service: CategoryService = Depends(get_category_service)
):
    return service.create(data)


@router.put(
    "/{category_id}",
    response_model=CategoryResponse
)
def update_category(
    category_id: int,
    data: CategoryCreate,
    service: CategoryService = Depends(get_category_service)
):
    return service.update(category_id, data)


@router.patch("/{category_id}", response_model=CategoryResponse)
def patch_category(
    category_id: int,
    data: CategoryUpdate,
    service: CategoryService = Depends(get_category_service)
):
    return service.patch(category_id, data)


@router.delete("/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    service: CategoryService = Depends(get_category_service)
):
    service.delete(category_id)

    return Response(status_code=204)
