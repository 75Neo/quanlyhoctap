"""HTTP routes for the attendance module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    CurrentUser,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.presentation.http.attendance_schemas_attendance import (
    AttendanceListResponse,
    AttendanceResponse,
    CreateAttendanceBody,
    UpdateAttendanceBody,
)
from app.resources import AttendanceOperations, ResourcesDependency, get_session
from app.shared.resource_http import unwrap_resource

attendance_router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(require_roles(Role.LECTURER)),
    ],
)


def get_attendance_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> AttendanceOperations:
    return resources.attendance_use_cases(session)


AttendanceDependency = Annotated[AttendanceOperations, Depends(get_attendance_service)]


@attendance_router.post(
    "",
    response_model=AttendanceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_attendance(
    body: CreateAttendanceBody, service: AttendanceDependency, user: CurrentUser
) -> AttendanceResponse:
    return AttendanceResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump(), user.id))
    )


@attendance_router.get("", response_model=AttendanceListResponse)
def list_attendance(
    service: AttendanceDependency,
    user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> AttendanceListResponse:
    items, total = service.list_page.execute(page, limit, user.id)
    return AttendanceListResponse(
        items=[AttendanceResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@attendance_router.get(
    "/{class_session_id}/{enrollment_id}", response_model=AttendanceResponse
)
def get_attendance(
    class_session_id: UUID,
    enrollment_id: UUID,
    service: AttendanceDependency,
    user: CurrentUser,
) -> AttendanceResponse:
    return AttendanceResponse.model_validate(
        unwrap_resource(
            service.get.execute((str(class_session_id), str(enrollment_id)), user.id)
        )
    )


@attendance_router.patch(
    "/{class_session_id}/{enrollment_id}",
    response_model=AttendanceResponse,
)
def update_attendance(
    class_session_id: UUID,
    enrollment_id: UUID,
    body: UpdateAttendanceBody,
    service: AttendanceDependency,
    user: CurrentUser,
) -> AttendanceResponse:
    result = service.update.execute(
        (str(class_session_id), str(enrollment_id)),
        body.model_dump(exclude_unset=True),
        user.id,
    )
    return AttendanceResponse.model_validate(unwrap_resource(result))
