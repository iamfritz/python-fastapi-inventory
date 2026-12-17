
from datetime import timedelta

import jwt

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.models.refresh_token import RefreshToken

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    ProfileUpdate
)

from app.core.config import settings

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_token,
    utc_now
)


# Reduces timing differences for unknown users.
DUMMY_PASSWORD_HASH = hash_password(
    "dummy-password-not-used-for-login"
)


class AuthService:

    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str):

        query = select(User).where(
            User.email == email.lower()
        )

        return self.db.scalars(query).first()

    def register(
        self,
        data: RegisterRequest
    ) -> User:

        if self.get_user_by_email(data.email):
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        user = User(
            name=data.name.strip(),
            email=data.email.lower(),
            password_hash=hash_password(
                data.password
            ),
            is_active=True
        )

        self.db.add(user)

        try:
            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        self.db.refresh(user)

        return user

    def login(self, data: LoginRequest):

        user = self.get_user_by_email(
            data.email
        )

        stored_hash = (
            user.password_hash
            if user and user.password_hash
            else DUMMY_PASSWORD_HASH
        )

        valid_password = verify_password(
            data.password,
            stored_hash
        )

        if (
            not user
            or not user.password_hash
            or not valid_password
            or not user.is_active
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        return self.issue_tokens(user)

    def issue_tokens(self, user: User):

        access_token = create_access_token(
            user.id
        )

        refresh_token = create_refresh_token(
            user.id
        )

        now = utc_now()

        record = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            created_at=now,
            expires_at=now + timedelta(
                days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
            )
        )

        self.db.add(record)
        self.db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user
        }

    def refresh(self, token: str):

        try:
            payload = decode_token(
                token,
                "refresh"
            )

            user_id = int(payload["sub"])

        except (
            jwt.InvalidTokenError,
            ValueError,
            TypeError
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired refresh token"
            )

        query = (
            select(RefreshToken)
            .where(
                RefreshToken.token_hash
                == hash_token(token)
            )
            .with_for_update()
        )

        record = self.db.scalars(query).first()

        if (
            not record
            or record.revoked_at is not None
            or record.expires_at <= utc_now()
            or record.user_id != user_id
        ):
            self.db.rollback()

            raise HTTPException(
                status_code=401,
                detail="Invalid refresh session"
            )

        user = self.db.get(User, user_id)

        if not user or not user.is_active:
            self.db.rollback()

            raise HTTPException(
                status_code=401,
                detail="User is unavailable"
            )

        # Revoke the previous refresh token.
        record.revoked_at = utc_now()

        # Save revocation and new token together.
        return self.issue_tokens(user)

    def logout(self, token: str):

        query = (
            select(RefreshToken)
            .where(
                RefreshToken.token_hash
                == hash_token(token)
            )
            .with_for_update()
        )

        record = self.db.scalars(query).first()

        if record and record.revoked_at is None:
            record.revoked_at = utc_now()

        self.db.commit()

    def update_profile(
        self,
        user: User,
        data: ProfileUpdate
    ) -> User:

        updates = data.model_dump(exclude_unset=True)

        for field, value in updates.items():
            if value is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{field} cannot be null"
                )

        if "name" in updates:
            updates["name"] = updates["name"].strip()

            if len(updates["name"]) < 2:
                raise HTTPException(
                    status_code=422,
                    detail="Name is too short"
                )

        if "email" in updates:
            updates["email"] = updates["email"].lower()

            existing_user = self.get_user_by_email(
                updates["email"]
            )

            if existing_user and existing_user.id != user.id:
                raise HTTPException(
                    status_code=409,
                    detail="Email already registered"
                )

        for field, value in updates.items():
            setattr(user, field, value)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Unable to update profile"
            )

        self.db.refresh(user)

        return user