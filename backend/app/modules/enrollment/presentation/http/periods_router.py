"""HTTP routes for the registration module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.enrollment.presentation.http.periods_schemas_registration_period import (
    CreateRegistrationPeriodBody,
    RegistrationPeriodListResponse,
    RegistrationPeriodResponse,
    UpdateRegistrationPeriodBody,
)
from app.resources import RegistrationPeriodOperations, ResourcesDependency, get_session
from app.shared.resource_http import unwrap_resource

registration_period_router = APIRouter(
    prefix="/registration-periods",
    tags=["RegistrationPeriod"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
registration_period_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_registration_period_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> RegistrationPeriodOperations:
    return resources.registration_period_use_cases(session)


RegistrationPeriodDependency = Annotated[
    RegistrationPeriodOperations, Depends(get_registration_period_service)
]


@registration_period_router.post(
    "",
    response_model=RegistrationPeriodResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=registration_period_write_access,
)
def create_registration_period(
    body: CreateRegistrationPeriodBody, service: RegistrationPeriodDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@registration_period_router.get("", response_model=RegistrationPeriodListResponse)
def list_registration_period(
    service: RegistrationPeriodDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> RegistrationPeriodListResponse:
    items, total = service.list_page.execute(page, limit)
    return RegistrationPeriodListResponse(
        items=[RegistrationPeriodResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@registration_period_router.get("/{id}", response_model=RegistrationPeriodResponse)
def get_registration_period(
    id: UUID, service: RegistrationPeriodDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@registration_period_router.patch(
    "/{id}",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def update_registration_period(
    id: UUID, body: UpdateRegistrationPeriodBody, service: RegistrationPeriodDependency
) -> RegistrationPeriodResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return RegistrationPeriodResponse.model_validate(unwrap_resource(result))


@registration_period_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=registration_period_write_access,
)
def delete_registration_period(
    id: UUID, service: RegistrationPeriodDependency
) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)


@registration_period_router.post(
    "/{id}/open",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def open_registration_period(
    id: UUID, service: RegistrationPeriodDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(service.open.execute(str(id)))
    )


@registration_period_router.post(
    "/{id}/close",
    response_model=RegistrationPeriodResponse,
    dependencies=registration_period_write_access,
)
def close_registration_period(
    id: UUID, service: RegistrationPeriodDependency
) -> RegistrationPeriodResponse:
    return RegistrationPeriodResponse.model_validate(
        unwrap_resource(service.close.execute(str(id)))
    )
