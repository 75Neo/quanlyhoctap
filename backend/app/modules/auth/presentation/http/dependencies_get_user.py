from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import GetUserUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_get_user_use_case(
    use_cases: AuthUseCasesDependency,
) -> GetUserUseCase:
    return use_cases.get_user


GetUserDependency = Annotated[GetUserUseCase, Depends(get_get_user_use_case)]
