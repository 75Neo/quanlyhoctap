"""HTTP routes for the enrollment module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    CurrentUser,
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.enrollment.application.commands.enrollments.cancel_course_registration import (
    CancelCourseRegistration,
)
from app.modules.enrollment.application.commands.enrollments.create_enrollment import (
    CreateEnrollment,
)
from app.modules.enrollment.application.commands.enrollments.delete_enrollment import (
    DeleteEnrollment,
)
from app.modules.enrollment.application.commands.enrollments.register_course_class import (
    RegisterCourseClass,
)
from app.modules.enrollment.application.commands.enrollments.update_enrollment import (
    UpdateEnrollment,
)
from app.modules.enrollment.application.queries.enrollments.get_enrollment import (
    GetEnrollment,
)
from app.modules.enrollment.application.queries.enrollments.list_enrollments import (
    ListEnrollments,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.presentation.http.dependencies import (
    EnrollmentCommandsDependency,
    EnrollmentQueriesDependency,
)
from app.modules.enrollment.presentation.http.enrollments.schemas import (
    CreateEnrollmentBody,
    EnrollmentListResponse,
    EnrollmentResponse,
    UpdateEnrollmentBody,
)
from app.modules.student_portal.http_api import (
    ListMyEnrollments,
    StudentPortalQueriesDependency,
)
from app.shared.http import unwrap_resource

enrollment_router = APIRouter(
    prefix="/enrollments",
    tags=["Enrollment"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(get_current_user),
        Depends(require_roles(Role.ADMIN, Role.ACADEMIC_AFFAIRS)),
    ],
)
enrollment_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]

student_enrollment_router = APIRouter(
    prefix="/my/enrollments",
    tags=["StudentEnrollment"],
    dependencies=[Depends(verify_request_origin), Depends(require_roles(Role.STUDENT))],
)


class StudentRegistrationBody(BaseModel):
    course_class_id: UUID
    registration_period_id: UUID


@student_enrollment_router.get("", response_model=EnrollmentListResponse)
def list_my_enrollments(
    user: CurrentUser,
    portal: StudentPortalQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    semester_id: UUID | None = None,
    status: EnrollmentStatus | None = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> EnrollmentListResponse:
    items = portal.enrollments.handle(
        ListMyEnrollments(
            user.id, semester_id, status.value if status else None, search
        )
    )
    return EnrollmentListResponse(
        items=[
            EnrollmentResponse.model_validate(item)
            for item in items[(page - 1) * limit : page * limit]
        ],
        page=page,
        limit=limit,
        total=len(items),
    )


@student_enrollment_router.post(
    "", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED
)
def register_course_class(
    body: StudentRegistrationBody,
    commands: EnrollmentCommandsDependency,
    user: CurrentUser,
) -> EnrollmentResponse:
    result = commands.register.handle(
        RegisterCourseClass(
            user.id, str(body.course_class_id), str(body.registration_period_id)
        )
    )
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@student_enrollment_router.delete("/{id}", response_model=EnrollmentResponse)
def cancel_course_registration(
    id: UUID, commands: EnrollmentCommandsDependency, user: CurrentUser
) -> EnrollmentResponse:
    result = commands.cancel.handle(CancelCourseRegistration(str(id), user.id))
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@enrollment_router.post(
    "",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=enrollment_write_access,
)
def create_enrollment(
    body: CreateEnrollmentBody, commands: EnrollmentCommandsDependency
) -> EnrollmentResponse:
    return EnrollmentResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateEnrollment(body.model_dump())))
    )


@enrollment_router.get("", response_model=EnrollmentListResponse)
def list_enrollment(
    queries: EnrollmentQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
    status_filter: Annotated[EnrollmentStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> EnrollmentListResponse:
    listed = queries.list_page.handle(
        ListEnrollments(
            page,
            limit,
            str(course_class_id) if course_class_id else None,
            status_filter,
            search,
        )
    )
    return EnrollmentListResponse(
        items=[EnrollmentResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@enrollment_router.get("/{id}", response_model=EnrollmentResponse)
def get_enrollment(
    id: UUID, queries: EnrollmentQueriesDependency
) -> EnrollmentResponse:
    return EnrollmentResponse.model_validate(
        unwrap_resource(queries.get.handle(GetEnrollment((str(id),))))
    )


@enrollment_router.patch(
    "/{id}", response_model=EnrollmentResponse, dependencies=enrollment_write_access
)
def update_enrollment(
    id: UUID, body: UpdateEnrollmentBody, commands: EnrollmentCommandsDependency
) -> EnrollmentResponse:
    result = commands.update.handle(
        UpdateEnrollment((str(id),), body.model_dump(exclude_unset=True))
    )
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@enrollment_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=enrollment_write_access,
)
def delete_enrollment(id: UUID, commands: EnrollmentCommandsDependency) -> Response:
    unwrap_resource(commands.delete.handle(DeleteEnrollment((str(id),))))
    return Response(status_code=204)
