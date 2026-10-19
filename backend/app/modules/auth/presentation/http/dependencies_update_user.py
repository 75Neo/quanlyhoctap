from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import UpdateUserUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_update_user_use_case(
    use_cases: AuthUseCasesDependency,
) -> UpdateUserUseCase:
    return use_cases.update_user


UpdateUserDependency = Annotated[UpdateUserUseCase, Depends(get_update_user_use_case)]
