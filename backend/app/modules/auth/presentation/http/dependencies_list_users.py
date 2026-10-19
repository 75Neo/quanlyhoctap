from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import ListUsersUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_list_users_use_case(
    use_cases: AuthUseCasesDependency,
) -> ListUsersUseCase:
    return use_cases.list_users


ListUsersDependency = Annotated[ListUsersUseCase, Depends(get_list_users_use_case)]
