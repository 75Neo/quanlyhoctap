from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.contracts import (
    CreateCourseRequest,
    UpdateCourseRequest,
)
from app.modules.academic.domain.types import CourseStatus
from app.modules.academic.presentation.http.courses_dependencies import (
    CourseUseCasesDependency,
)
from app.modules.academic.presentation.http.courses_errors import unwrap_result
from app.modules.academic.presentation.http.courses_schemas import (
    AddCoursePrerequisiteBody,
    CourseListResponse,
    CoursePrerequisiteResponse,
    CourseResponse,
    CreateCourseBody,
    UpdateCourseBody,
    UpdateCoursePrerequisiteBody,
)
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    get_current_user,
    require_roles,
    verify_request_origin,
)

course_router = APIRouter(
    prefix="/courses",
    tags=["Courses"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)

_write_dependencies = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@course_router.post(
    "",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_course(
    body: CreateCourseBody, use_cases: CourseUseCasesDependency
) -> CourseResponse:
    course = unwrap_result(
        use_cases.create_course.execute(CreateCourseRequest(**body.model_dump()))
    )
    return CourseResponse.model_validate(course)


@course_router.get("", response_model=CourseListResponse)
def list_courses(
    use_cases: CourseUseCasesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[CourseStatus | None, Query(alias="status")] = None,
) -> CourseListResponse:
    courses, total = use_cases.list_courses.execute(page, limit, status_filter)
    return CourseListResponse(
        items=[CourseResponse.model_validate(course) for course in courses],
        page=page,
        limit=limit,
        total=total,
    )


@course_router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: UUID, use_cases: CourseUseCasesDependency) -> CourseResponse:
    course = unwrap_result(use_cases.get_course.execute(str(course_id)))
    return CourseResponse.model_validate(course)


@course_router.patch(
    "/{course_id}", response_model=CourseResponse, dependencies=_write_dependencies
)
def update_course(
    course_id: UUID, body: UpdateCourseBody, use_cases: CourseUseCasesDependency
) -> CourseResponse:
    course = unwrap_result(
        use_cases.update_course.execute(
            UpdateCourseRequest(
                id=str(course_id), **body.model_dump(exclude_unset=True)
            )
        )
    )
    return CourseResponse.model_validate(course)


@course_router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_course(course_id: UUID, use_cases: CourseUseCasesDependency) -> Response:
    unwrap_result(use_cases.delete_course.execute(str(course_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@course_router.get(
    "/{course_id}/prerequisites", response_model=list[CoursePrerequisiteResponse]
)
def list_course_prerequisites(
    course_id: UUID, use_cases: CourseUseCasesDependency
) -> list[CoursePrerequisiteResponse]:
    prerequisites = unwrap_result(use_cases.list_prerequisites.execute(str(course_id)))
    return [CoursePrerequisiteResponse.model_validate(item) for item in prerequisites]


@course_router.post(
    "/{course_id}/prerequisites",
    response_model=CoursePrerequisiteResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def add_course_prerequisite(
    course_id: UUID,
    body: AddCoursePrerequisiteBody,
    use_cases: CourseUseCasesDependency,
) -> CoursePrerequisiteResponse:
    prerequisite = unwrap_result(
        use_cases.add_prerequisite.execute(
            str(course_id), str(body.prerequisite_course_id), body.minimum_grade
        )
    )
    return CoursePrerequisiteResponse.model_validate(prerequisite)


@course_router.patch(
    "/{course_id}/prerequisites/{prerequisite_id}",
    response_model=CoursePrerequisiteResponse,
    dependencies=_write_dependencies,
)
def update_course_prerequisite(
    course_id: UUID,
    prerequisite_id: UUID,
    body: UpdateCoursePrerequisiteBody,
    use_cases: CourseUseCasesDependency,
) -> CoursePrerequisiteResponse:
    prerequisite = unwrap_result(
        use_cases.update_prerequisite.execute(
            str(course_id), str(prerequisite_id), body.minimum_grade
        )
    )
    return CoursePrerequisiteResponse.model_validate(prerequisite)


@course_router.delete(
    "/{course_id}/prerequisites/{prerequisite_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def remove_course_prerequisite(
    course_id: UUID, prerequisite_id: UUID, use_cases: CourseUseCasesDependency
) -> Response:
    unwrap_result(
        use_cases.remove_prerequisite.execute(str(course_id), str(prerequisite_id))
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
