
from fastapi import HTTPException
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserService:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, search: str = ""):
        query = select(User).order_by(User.id)

        search = search.strip()

        if search:
            query = query.where(
                or_(
                    User.name.ilike(f"%{search}%"),
                    User.email.ilike(f"%{search}%")
                )
            )

        return self.db.scalars(query).all()

    def get_by_id(self, user_id: int) -> User:
        user = self.db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    def create(self, data: UserCreate) -> User:
        user = User(**data.model_dump())

        self.db.add(user)

        return self._save(user)

    def update(
        self,
        user_id: int,
        data: UserCreate
    ) -> User:

        user = self.get_by_id(user_id)

        user.name = data.name
        user.email = data.email

        return self._save(user)

    def patch(
        self,
        user_id: int,
        data: UserUpdate
    ) -> User:

        user = self.get_by_id(user_id)

        update_data = data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        for key, value in update_data.items():
            setattr(user, key, value)

        return self._save(user)

    def delete(self, user_id: int) -> None:
        user = self.get_by_id(user_id)

        self.db.delete(user)
        self._commit()

    def _commit(self):
        try:
            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="User database constraint conflict"
            )

    def _save(self, user: User) -> User:
        self._commit()
        self.db.refresh(user)

        return user
