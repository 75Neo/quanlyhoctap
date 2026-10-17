"""Typed application resources shared through FastAPI's lifespan."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, TypedDict

from fastapi import Depends, Request
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.auth.application.use_cases import (
    AuthenticateUseCase,
    ChangePasswordUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
    LoginUseCase,
    LogoutUseCase,
    ResetUserPasswordUseCase,
    UpdateUserUseCase,
)


@dataclass(frozen=True, slots=True)
class AuthUseCases:
    login: LoginUseCase
    authenticate: AuthenticateUseCase
    change_password: ChangePasswordUseCase
    create_user: CreateUserUseCase
    get_user: GetUserUseCase
    list_users: ListUsersUseCase
    logout: LogoutUseCase
    reset_user_password: ResetUserPasswordUseCase
    update_user: UpdateUserUseCase


@dataclass(frozen=True, slots=True)
class AppResources:
    config: AppConfig
    database_engine: Engine
    auth_use_cases: Callable[[Session], AuthUseCases]


class LifespanState(TypedDict):
    resources: AppResources


def get_resources(request: Request) -> AppResources:
    resources = request.scope.get("state", {}).get("resources")
    if not isinstance(resources, AppResources):
        raise TypeError(
            "Expected initialized AppResources from the application lifespan"
        )
    return resources


ResourcesDependency = Annotated[AppResources, Depends(get_resources)]
