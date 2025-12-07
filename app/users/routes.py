import logging
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Response, status
from sqlmodel import Session

from app.core.config import settings
from app.core.utils import Timer
from app.db.config import get_session

from .schemas import (
    AdminUserUpdate,
    Token,
    UserCreate,
    UserData,
    UserLogin,
    UserUpdate,
)
from .services import AuthService, UserService

logger = logging.getLogger(__name__)
user_router = APIRouter()


@user_router.post("/user", response_model=UserData, status_code=status.HTTP_201_CREATED)
async def user_register(
    user_data: Annotated[UserCreate, Form()], session: Session = Depends(get_session)
) -> UserData:
    timer = Timer()
    normalized_user = user_data.model_copy(
        update={
            "name": user_data.name.strip().lower(),
            "email": user_data.email.strip().lower(),
        }
    )
    timer.mark("sanitize email")
    try:
        if UserService.get_user_by_email(normalized_user.email, session):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, detail="User already exist"
            )
        timer.mark("get user email")
        new_user = UserService.create_user(normalized_user, session)
        timer.mark("create user")
        return new_user

    except HTTPException:
        raise


@user_router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[UserLogin, Form()],
    session: Session = Depends(get_session),
) -> Token:
    user = AuthService.authenticate_user(form_data.email, form_data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthService.create_access_token(
        data={"sub": user.email, "role": user.role.value},
        expires_delta=access_token_expires,
    )
    return Token(access_token=access_token, token_type="bearer")


@user_router.get(
    "/users/me",
    response_model=UserData,
    status_code=status.HTTP_200_OK,
)
async def read_current_user(
    current_user=Depends(UserService.get_current_active_user),
) -> UserData:
    return current_user


@user_router.get(
    "/users",
    response_model=list[UserData],
    status_code=status.HTTP_200_OK,
)
async def list_users(
    session: Session = Depends(get_session),
    _: Annotated[object, Depends(UserService.require_admin)] = None,
) -> list[UserData]:
    return UserService.list_users(session)


@user_router.patch(
    "/users/me",
    response_model=UserData,
    status_code=status.HTTP_200_OK,
)
async def update_current_user(
    user_update: Annotated[UserUpdate, Form()],
    session: Session = Depends(get_session),
    current_user=Depends(UserService.get_current_active_user),
) -> UserData:
    return UserService.update_user(current_user, user_update, session)


@user_router.delete(
    "/users/me",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_current_user(
    session: Session = Depends(get_session),
    current_user=Depends(UserService.get_current_active_user),
) -> Response:
    UserService.delete_user(current_user, session)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@user_router.patch(
    "/users/{user_id}",
    response_model=UserData,
    status_code=status.HTTP_200_OK,
)
async def admin_update_user(
    user_id: int,
    user_update: Annotated[AdminUserUpdate, Form()],
    session: Session = Depends(get_session),
    _: Annotated[object, Depends(UserService.require_admin)] = None,
) -> UserData:
    user = UserService.get_user_by_id(user_id, session)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserService.update_user(user, user_update, session)


@user_router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def admin_delete_user(
    user_id: int,
    session: Session = Depends(get_session),
    _: Annotated[object, Depends(UserService.require_admin)] = None,
) -> Response:
    user = UserService.get_user_by_id(user_id, session)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")
    UserService.delete_user(user, session)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
