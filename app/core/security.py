
import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from pwdlib import PasswordHash
from app.core.config import settings


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str
) -> bool:
    return password_hasher.verify(
        password,
        password_hash
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(
        tzinfo=None
    )


def hash_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_token(
    user_id: int,
    token_type: str,
    expires_delta: timedelta
) -> str:

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": str(uuid4())
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )


def create_access_token(user_id: int) -> str:

    return create_token(
        user_id=user_id,
        token_type="access",
        expires_delta=timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
    )


def create_refresh_token(user_id: int) -> str:

    return create_token(
        user_id=user_id,
        token_type="refresh",
        expires_delta=timedelta(
            days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
    )


def decode_token(
    token: str,
    expected_type: str
) -> dict:

    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={
            "require": [
                "sub",
                "type",
                "iat",
                "exp",
                "jti"
            ]
        }
    )

    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError(
            "Invalid token type"
        )

    return payload
