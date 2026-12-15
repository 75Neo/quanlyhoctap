"""HTTP routes for the registration module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.enrollment.application.commands.periods.close_registration_period import (
    CloseRegistrationPeriod,
)
from app.modules.enrollment.application.commands.periods.create_registration_period import (
    CreateRegistrationPeriod,
)
from app.modules.enrollment.application.commands.periods.delete_registration_period import (
    DeleteRegistrationPeriod,
)
from app.modules.enrollment.application.commands.periods.open_registration_period import (
    OpenRegistrationPeriod,
)
from app.modules.enrollment.application.commands.periods.update_registration_period import (
    UpdateRegistrationPeriod,
)
from app.modules.enrollment.application.queries.periods.get_registration_period import (
    GetRegistrationPeriod,
)
from app.modules.enrollment.application.queries.periods.list_registration_periods import (
    ListRegistrationPeriods,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus
from app.modules.enrollment.presentation.http.dependencies import (
    RegistrationPeriodCommandsDependency,
    RegistrationPeriodQueriesDependency,
)
from app.modules.enrollment.presentation.http.periods.schemas import (
    CreateRegistrationPeriodBody,
    RegistrationPeriodListResponse,
    RegistrationPeriodResponse,
    UpdateRegistrationPeriodBody,
)
from app.shared.http import unwrap_resource

registration_period_router = APIRouter(
    prefix="/registration-periods",
    tags=["RegistrationPeriod"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
registration_period_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@registration_period_router.post(
    "",
    response_model=RegistrationPeriodResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=registration_period_write_access,
)
def create_registration_period(
    body: CreateRegistrationPeriodBody, commands: RegistrationPeriodCommandsDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(
            commands.create.handle(CreateRegistrationPeriod(body.model_dump()))
        )
    )


@registration_period_router.get("", response_model=RegistrationPeriodListResponse)
def list_registration_period(
    queries: RegistrationPeriodQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    semester_id: UUID | None = None,
    status_filter: Annotated[
        RegistrationPeriodStatus | None, Query(alias="status")
    ] = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> RegistrationPeriodListResponse:
    listed = queries.list_page.handle(
        ListRegistrationPeriods(
            page,
            limit,
            str(semester_id) if semester_id else None,
            status_filter,
            search,
        )
    )
    return RegistrationPeriodListResponse(
        items=[
            RegistrationPeriodResponse.model_validate(item) for item in listed.items
        ],
        page=page,
        limit=limit,
        total=listed.total,
    )


@registration_period_router.get("/{id}", response_model=RegistrationPeriodResponse)
def get_registration_period(
    id: UUID, queries: RegistrationPeriodQueriesDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(queries.get.handle(GetRegistrationPeriod((str(id),))))
    )


@registration_period_router.patch(
    "/{id}",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def update_registration_period(
    id: UUID,
    body: UpdateRegistrationPeriodBody,
    commands: RegistrationPeriodCommandsDependency,
) -> RegistrationPeriodResponse:
    result = commands.update.handle(
        UpdateRegistrationPeriod((str(id),), body.model_dump(exclude_unset=True))
    )
    return RegistrationPeriodResponse.model_validate(unwrap_resource(result))


@registration_period_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=registration_period_write_access,
)
def delete_registration_period(
    id: UUID, commands: RegistrationPeriodCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteRegistrationPeriod((str(id),))))
    return Response(status_code=204)


@registration_period_router.post(
    "/{id}/open",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def open_registration_period(
    id: UUID, commands: RegistrationPeriodCommandsDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(commands.open.handle(OpenRegistrationPeriod(str(id))))
    )


@registration_period_router.post(
    "/{id}/close",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def close_registration_period(
    id: UUID, commands: RegistrationPeriodCommandsDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(commands.close.handle(CloseRegistrationPeriod(str(id))))
    )
