from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class CategoryBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100
    )

    slug: str = Field(
        ...,
        min_length=1,
        max_length=120
    )

    description: Optional[str] = None

    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    slug: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=120
    )

    description: Optional[str] = None

    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class CategorySummary(BaseModel):
    id: int
    name: str
    slug: str
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )