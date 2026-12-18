
from fastapi import APIRouter, Depends, Response, HTTPException
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.models.user import User

from app.dependencies import get_db
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse
)
from app.services.user_service import UserService


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


def get_user_service(
    db: Session = Depends(get_db)
) -> UserService:
    return UserService(db)


@router.get("", response_model=list[UserResponse])
def get_users(
    search: str = "",
    service: UserService = Depends(get_user_service)
):
    return service.get_all(search)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service)
):
    return service.get_by_id(user_id)


@router.post("", response_model=UserResponse, status_code=201)
def create_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service)
):
    return service.create(data)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserCreate,
    service: UserService = Depends(get_user_service)
):
    return service.update(user_id, data)


@router.patch("/{user_id}", response_model=UserResponse)
def patch_user(
    user_id: int,
    data: UserUpdate,
    service: UserService = Depends(get_user_service)
):
    return service.patch(user_id, data)


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    # Prevent deletion of the logged-in user
    if user_id == current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete your own account",
        )

    service.delete(user_id)
