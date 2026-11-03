"""HTTP routes for the attendance module."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import CurrentUser, require_roles, verify_request_origin
from app.modules.course_class.application.commands.attendance.create_attendance import (
    CreateAttendance,
)
from app.modules.course_class.application.commands.attendance.update_attendance import (
    UpdateAttendance,
)
from app.modules.course_class.application.queries.attendance.get_attendance import (
    GetAttendance,
)
from app.modules.course_class.application.queries.attendance.list_attendance_records import (
    ListAttendanceRecords,
)
from app.modules.course_class.presentation.http.attendance.schemas import (
    AttendanceListResponse,
    AttendanceResponse,
    CreateAttendanceBody,
    UpdateAttendanceBody,
)
from app.modules.course_class.presentation.http.dependencies import (
    AttendanceCommandsDependency,
    AttendanceQueriesDependency,
)
from app.shared.http import unwrap_resource

attendance_router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(require_roles(Role.LECTURER)),
    ],
)


@attendance_router.post(
    "",
    response_model=AttendanceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_attendance(
    body: CreateAttendanceBody,
    commands: AttendanceCommandsDependency,
    user: CurrentUser,
) -> AttendanceResponse:
    return AttendanceResponse.model_validate(
        unwrap_resource(
            commands.create.handle(CreateAttendance(body.model_dump(), user.id))
        )
    )


@attendance_router.get("", response_model=AttendanceListResponse)
def list_attendance(
    queries: AttendanceQueriesDependency,
    user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    class_session_id: UUID | None = None,
) -> AttendanceListResponse:
    listed = queries.list_page.handle(
        ListAttendanceRecords(
            page,
            limit,
            user.id,
            str(class_session_id) if class_session_id else None,
        )
    )
    return AttendanceListResponse(
        items=[AttendanceResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@attendance_router.get(
    "/{class_session_id}/{enrollment_id}", response_model=AttendanceResponse
)
def get_attendance(
    class_session_id: UUID,
    enrollment_id: UUID,
    queries: AttendanceQueriesDependency,
    user: CurrentUser,
) -> AttendanceResponse:
    return AttendanceResponse.model_validate(
        unwrap_resource(
            queries.get.handle(
                GetAttendance((str(class_session_id), str(enrollment_id)), user.id)
            )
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
    commands: AttendanceCommandsDependency,
    user: CurrentUser,
) -> AttendanceResponse:
    result = commands.update.handle(
        UpdateAttendance(
            (str(class_session_id), str(enrollment_id)),
            body.model_dump(exclude_unset=True),
            user.id,
        )
    )
    return AttendanceResponse.model_validate(unwrap_resource(result))
