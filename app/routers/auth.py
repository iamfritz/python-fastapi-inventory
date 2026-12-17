
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
    Cookie
)

from sqlalchemy.orm import Session

from app.dependencies import (
    get_db,
    get_current_user
)

from app.models.user import User
from app.core.config import settings

from app.services.auth_service import AuthService

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthUserResponse,
    TokenResponse,
    ChangePasswordRequest,
    ChangePasswordResponse,    
    ProfileUpdate, AuthUserResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


ALLOWED_ORIGINS = {
    "http://localhost:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000"
}


def verify_origin(request: Request):

    origin = request.headers.get("origin")

    #print("Request Origin:", origin)
    
    if origin not in ALLOWED_ORIGINS:
        raise HTTPException(
            status_code=403,
            detail="Origin not allowed"
        )


def get_auth_service(
    db: Session = Depends(get_db)
) -> AuthService:

    return AuthService(db)


def set_refresh_cookie(
    response: Response,
    token: str
):

    response.set_cookie(
        key="refresh_token",
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=(
            settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
            * 86400
        ),
        path=f"{settings.API_PREFIX}/auth"
    )


def token_response(
    response: Response,
    result: dict
):

    set_refresh_cookie(
        response,
        result["refresh_token"]
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": result["access_token"],
        "token_type": "bearer",
        "user": result["user"]
    }


@router.post(
    "/register",
    response_model=AuthUserResponse,
    status_code=201
)
def register(
    data: RegisterRequest,
    service: AuthService = Depends(
        get_auth_service
    )
):

    if not settings.ALLOW_REGISTRATION:
        raise HTTPException(
            status_code=403,
            detail="Registration is disabled"
        )

    return service.register(data)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(verify_origin)]
)
def login(
    data: LoginRequest,
    response: Response,
    service: AuthService = Depends(
        get_auth_service
    )
):

    result = service.login(data)

    return token_response(response, result)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(verify_origin)]
)
def refresh(
    response: Response,
    refresh_token: Optional[str] = Cookie(
        default=None
    ),
    service: AuthService = Depends(
        get_auth_service
    )
):

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token is missing"
        )

    result = service.refresh(refresh_token)

    return token_response(response, result)


@router.get(
    "/me",
    response_model=AuthUserResponse
)
def get_me(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user


@router.post(
    "/logout",
    dependencies=[Depends(verify_origin)]
)
def logout(
    response: Response,
    refresh_token: Optional[str] = Cookie(
        default=None
    ),
    service: AuthService = Depends(
        get_auth_service
    )
):

    if refresh_token:
        service.logout(refresh_token)

    response.delete_cookie(
        key="refresh_token",
        path=f"{settings.API_PREFIX}/auth",
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax"
    )

    return {
        "message": "Successfully logged out"
    }


@router.patch(
    "/me",
    response_model=AuthUserResponse,
    status_code=200
)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service)
):
    return service.update_profile(current_user, data)


@router.patch(
    "/change-password",
    response_model=ChangePasswordResponse,
    status_code=200
)
def change_password(
    data: ChangePasswordRequest,
    response: Response,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service)
):

    service.change_password(current_user, data)

    response.delete_cookie(
        key="refresh_token",
        path=f"{settings.API_PREFIX}/auth",
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax"
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "message": (
            "Password changed successfully. "
            "Please log in again."
        )
    }