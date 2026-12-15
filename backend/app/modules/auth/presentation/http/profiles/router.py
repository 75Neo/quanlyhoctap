"""HTTP endpoints for student and lecturer profiles."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.application.commands.lecturers.create_lecturer_profile import (
    CreateLecturerProfile,
)
from app.modules.auth.application.commands.lecturers.delete_lecturer_profile import (
    DeleteLecturerProfile,
)
from app.modules.auth.application.commands.lecturers.update_lecturer_profile import (
    UpdateLecturerProfile,
)
from app.modules.auth.application.commands.students.create_student_profile import (
    CreateStudentProfile,
)
from app.modules.auth.application.commands.students.delete_student_profile import (
    DeleteStudentProfile,
)
from app.modules.auth.application.commands.students.update_student_profile import (
    UpdateStudentProfile,
)
from app.modules.auth.application.queries.lecturers.get_lecturer_profile import (
    GetLecturerProfile,
)
from app.modules.auth.application.queries.lecturers.list_lecturer_profiles import (
    ListLecturerProfiles,
)
from app.modules.auth.application.queries.students.get_student_profile import (
    GetStudentProfile,
)
from app.modules.auth.application.queries.students.list_student_profiles import (
    ListStudentProfiles,
)
from app.modules.auth.domain.types import LecturerStatus, Role, StudentStatus
from app.modules.auth.presentation.http.dependencies import (
    CurrentUser,
    LecturerProfileCommandsDependency,
    LecturerProfileQueriesDependency,
    StudentProfileCommandsDependency,
    StudentProfileQueriesDependency,
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.auth.presentation.http.profiles.schemas import (
    CreateLecturerProfileBody,
    CreateStudentProfileBody,
    LecturerProfileListResponse,
    LecturerProfileResponse,
    StudentProfileListResponse,
    StudentProfileResponse,
    UpdateLecturerProfileBody,
    UpdateStudentProfileBody,
)
from app.shared.http import unwrap_resource

_access = [
    Depends(verify_request_origin),
    Depends(get_current_user),
    Depends(require_roles(Role.ADMIN, Role.ACADEMIC_AFFAIRS)),
]
_write = [Depends(require_roles(Role.ADMIN))]
student_router = APIRouter(
    prefix="/students", tags=["Student profiles"], dependencies=_access
)
lecturer_router = APIRouter(
    prefix="/lecturers", tags=["Lecturer profiles"], dependencies=_access
)


@student_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=StudentProfileResponse,
    dependencies=_write,
)
def create_student(
    body: CreateStudentProfileBody, commands: StudentProfileCommandsDependency
) -> StudentProfileResponse:
    return StudentProfileResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateStudentProfile(body.model_dump())))
    )


@student_router.get("", response_model=StudentProfileListResponse)
def list_students(
    user: CurrentUser,
    queries: StudentProfileQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=254),
    status: StudentStatus | None = None,
) -> StudentProfileListResponse:
    listed = queries.list_page.handle(
        ListStudentProfiles(
            page, limit, search, status, search_accounts=user.role is Role.ADMIN
        )
    )
    return StudentProfileListResponse(
        items=[StudentProfileResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@student_router.get("/{user_id}", response_model=StudentProfileResponse)
def get_student(
    user_id: UUID, queries: StudentProfileQueriesDependency
) -> StudentProfileResponse:
    return StudentProfileResponse.model_validate(
        unwrap_resource(queries.get.handle(GetStudentProfile((str(user_id),))))
    )


@student_router.patch(
    "/{user_id}", response_model=StudentProfileResponse, dependencies=_write
)
def update_student(
    user_id: UUID,
    body: UpdateStudentProfileBody,
    commands: StudentProfileCommandsDependency,
) -> StudentProfileResponse:
    return StudentProfileResponse.model_validate(
        unwrap_resource(
            commands.update.handle(
                UpdateStudentProfile(
                    (str(user_id),), body.model_dump(exclude_unset=True)
                )
            )
        )
    )


@student_router.delete(
    "/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=_write
)
def delete_student(
    user_id: UUID, commands: StudentProfileCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteStudentProfile((str(user_id),))))
    return Response(status_code=204)


@lecturer_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=LecturerProfileResponse,
    dependencies=_write,
)
def create_lecturer(
    body: CreateLecturerProfileBody, commands: LecturerProfileCommandsDependency
) -> LecturerProfileResponse:
    return LecturerProfileResponse.model_validate(
        unwrap_resource(
            commands.create.handle(CreateLecturerProfile(body.model_dump()))
        )
    )


@lecturer_router.get("", response_model=LecturerProfileListResponse)
def list_lecturers(
    user: CurrentUser,
    queries: LecturerProfileQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=254),
    status: LecturerStatus | None = None,
) -> LecturerProfileListResponse:
    listed = queries.list_page.handle(
        ListLecturerProfiles(
            page, limit, search, status, search_accounts=user.role is Role.ADMIN
        )
    )
    return LecturerProfileListResponse(
        items=[LecturerProfileResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@lecturer_router.get("/{user_id}", response_model=LecturerProfileResponse)
def get_lecturer(
    user_id: UUID, queries: LecturerProfileQueriesDependency
) -> LecturerProfileResponse:
    return LecturerProfileResponse.model_validate(
        unwrap_resource(queries.get.handle(GetLecturerProfile((str(user_id),))))
    )


@lecturer_router.patch(
    "/{user_id}", response_model=LecturerProfileResponse, dependencies=_write
)
def update_lecturer(
    user_id: UUID,
    body: UpdateLecturerProfileBody,
    commands: LecturerProfileCommandsDependency,
) -> LecturerProfileResponse:
    return LecturerProfileResponse.model_validate(
        unwrap_resource(
            commands.update.handle(
                UpdateLecturerProfile(
                    (str(user_id),), body.model_dump(exclude_unset=True)
                )
            )
        )
    )


@lecturer_router.delete(
    "/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=_write
)
def delete_lecturer(
    user_id: UUID, commands: LecturerProfileCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteLecturerProfile((str(user_id),))))
    return Response(status_code=204)
