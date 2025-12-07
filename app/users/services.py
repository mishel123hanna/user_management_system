from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from pwdlib import PasswordHash
from sqlmodel import Session, select

from app.core.config import settings
from app.db.config import get_session
from app.db.models import User, UserRole

from .dependencies import TokenBearer
from .schemas import (
    AdminUserUpdate,
    TokenData,
    UserCreate,
    UserData,
    UserUpdate,
)

password_hash = PasswordHash.recommended()


class UserService:
    @staticmethod
    def get_user_by_email(email: str, session: Session) -> User | None:
        res = session.exec(select(User).where(User.email == email))
        return res.one_or_none()

    @staticmethod
    def get_user_by_id(user_id: int, session: Session) -> User | None:
        return session.get(User, user_id)

    @staticmethod
    def get_current_user(
        token_data: Annotated[dict, Depends(TokenBearer())],
        session: Session = Depends(get_session),
    ):
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            email = token_data.get("sub")
            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email, role=token_data.get("role"))
        except jwt.InvalidTokenError:
            raise credentials_exception
        user = UserService.get_user_by_email(email=token_data.email, session=session)
        if user is None:
            raise credentials_exception
        return user

    @staticmethod
    def get_current_active_user(
        current_user: Annotated[User, Depends(get_current_user)],
    ):
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user"
            )
        return current_user

    @staticmethod
    def require_admin(
        current_user: Annotated[User, Depends(get_current_active_user)],
    ):
        if current_user.role != UserRole.admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required"
            )
        return current_user

    @staticmethod
    def create_user(user_data: UserCreate, session: Session) -> UserData:
        user_dict = user_data.model_dump(exclude={"confirm_password"})
        hashed_password = AuthService.get_password_hash(user_dict.pop("password"))
        new_user = User(**user_dict, hashed_password=hashed_password)
        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return new_user

    @staticmethod
    def list_users(session: Session):
        return session.exec(select(User)).all()

    @staticmethod
    def update_user(
        user: User, user_update: UserUpdate | AdminUserUpdate, session: Session
    ) -> User:
        updates = user_update.model_dump(
            exclude_unset=True,
            exclude={"confirm_password"},
        )
        password = updates.pop("password", None)
        if password:
            user.hashed_password = AuthService.get_password_hash(password)
        if email := updates.get("email"):
            updates["email"] = email.strip().lower()
        if name := updates.get("name"):
            updates["name"] = name.strip()
        for key, value in updates.items():
            if key in {"password", "confirm_password"}:
                continue
            setattr(user, key, value)
        session.add(user)
        session.commit()
        session.refresh(user)
        return user

    @staticmethod
    def delete_user(user: User, session: Session):
        session.delete(user)
        session.commit()


class AuthService:
    @staticmethod
    def verify_password(plain_password, hashed_password):
        return password_hash.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password):
        return password_hash.hash(password)

    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta | None = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    @staticmethod
    def authenticate_user(email: str, password: str, session: Session) -> User | None:
        user = UserService.get_user_by_email(email, session)
        if not user:
            return None
        if not AuthService.verify_password(password, user.hashed_password):
            return None
        return user
