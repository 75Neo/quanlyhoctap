from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import CreateUserUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_create_user_use_case(
    use_cases: AuthUseCasesDependency,
) -> CreateUserUseCase:
    return use_cases.create_user


CreateUserDependency = Annotated[CreateUserUseCase, Depends(get_create_user_use_case)]
