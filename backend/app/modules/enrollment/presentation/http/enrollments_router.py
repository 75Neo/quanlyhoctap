"""HTTP routes for the enrollment module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    CurrentUser,
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.presentation.http.enrollments_schemas_enrollment import (
    CreateEnrollmentBody,
    EnrollmentListResponse,
    EnrollmentResponse,
    UpdateEnrollmentBody,
)
from app.modules.student_portal.application.service import StudentPortalService
from app.modules.student_portal.infrastructure.queries import StudentPortalQueries
from app.resources import EnrollmentOperations, ResourcesDependency, get_session
from app.shared.resource_http import unwrap_resource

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
    session: Annotated[Session, Depends(get_session)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    semester_id: UUID | None = None,
    status: EnrollmentStatus | None = None,
) -> EnrollmentListResponse:
    items = StudentPortalService(StudentPortalQueries(session)).enrollments(
        user.id, semester_id, status.value if status else None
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


def get_enrollment_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> EnrollmentOperations:
    return resources.enrollment_use_cases(session)


EnrollmentDependency = Annotated[EnrollmentOperations, Depends(get_enrollment_service)]


@student_enrollment_router.post(
    "", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED
)
def register_course_class(
    body: StudentRegistrationBody, service: EnrollmentDependency, user: CurrentUser
) -> EnrollmentResponse:
    result = service.register.execute(
        user.id, str(body.course_class_id), str(body.registration_period_id)
    )
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@student_enrollment_router.delete("/{id}", response_model=EnrollmentResponse)
def cancel_course_registration(
    id: UUID, service: EnrollmentDependency, user: CurrentUser
) -> EnrollmentResponse:
    result = service.cancel.execute(str(id), user.id)
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@enrollment_router.post(
    "",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=enrollment_write_access,
)
def create_enrollment(
    body: CreateEnrollmentBody, service: EnrollmentDependency
) -> EnrollmentResponse:
    return EnrollmentResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@enrollment_router.get("", response_model=EnrollmentListResponse)
def list_enrollment(
    service: EnrollmentDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> EnrollmentListResponse:
    items, total = service.list_page.execute(page, limit)
    return EnrollmentListResponse(
        items=[EnrollmentResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@enrollment_router.get("/{id}", response_model=EnrollmentResponse)
def get_enrollment(id: UUID, service: EnrollmentDependency) -> EnrollmentResponse:
    return EnrollmentResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@enrollment_router.patch(
    "/{id}", response_model=EnrollmentResponse, dependencies=enrollment_write_access
)
def update_enrollment(
    id: UUID, body: UpdateEnrollmentBody, service: EnrollmentDependency
) -> EnrollmentResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return EnrollmentResponse.model_validate(unwrap_resource(result))


@enrollment_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=enrollment_write_access,
)
def delete_enrollment(id: UUID, service: EnrollmentDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)
