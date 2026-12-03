
from fastapi import APIRouter, Depends, Response, Query
from sqlalchemy.orm import Session

from typing import Optional

from app.dependencies import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from app.services.product_service import ProductService


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


def get_product_service(
    db: Session = Depends(get_db)
) -> ProductService:
    return ProductService(db)


@router.get("", response_model=list[ProductResponse])
def get_products(
    search: str = "",
    category_id: Optional[int] = Query(
        default=None,
        gt=0
    ),
    service: ProductService = Depends(
        get_product_service
    )
):
    return service.get_all(
        search=search,
        category_id=category_id
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    return service.get_by_id(product_id)


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_product_service)
):
    return service.create(data)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    data: ProductCreate,
    service: ProductService = Depends(get_product_service)
):
    return service.update(product_id, data)


@router.patch("/{product_id}", response_model=ProductResponse)
def patch_product(
    product_id: int,
    data: ProductUpdate,
    service: ProductService = Depends(get_product_service)
):
    return service.patch(product_id, data)


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    service.delete(product_id)

    return Response(status_code=204)
