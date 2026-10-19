from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.contracts import (
    CreateCurriculumRequest,
    CurriculumCourseRequest,
    UpdateCurriculumRequest,
)
from app.modules.academic.domain.types import CurriculumStatus
from app.modules.academic.presentation.http import (
    CreateCurriculumDependency,
    CurriculumUseCasesDependency,
)
from app.modules.academic.presentation.http.curriculums_errors import unwrap_result
from app.modules.academic.presentation.http.curriculums_schemas import (
    AddCurriculumCourseBody,
    CreateCurriculumBody,
    CurriculumCourseResponse,
    CurriculumListResponse,
    CurriculumResponse,
    UpdateCurriculumBody,
    UpdateCurriculumCourseBody,
)
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    get_current_user,
    require_roles,
    verify_request_origin,
)

curriculum_router = APIRouter(
    prefix="/curriculums",
    tags=["Curriculums"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)

_write_dependencies = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@curriculum_router.post(
    "",
    response_model=CurriculumResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_curriculum(
    body: CreateCurriculumBody, use_case: CreateCurriculumDependency
) -> CurriculumResponse:
    curriculum = unwrap_result(
        use_case.execute(CreateCurriculumRequest(code=body.code, name=body.name))
    )
    return CurriculumResponse.model_validate(curriculum)


@curriculum_router.get("", response_model=CurriculumListResponse)
def list_curriculums(
    use_cases: CurriculumUseCasesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[CurriculumStatus | None, Query(alias="status")] = None,
) -> CurriculumListResponse:
    items, total = use_cases.list_curriculums.execute(page, limit, status_filter)
    return CurriculumListResponse(
        items=[CurriculumResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@curriculum_router.get("/{curriculum_id}", response_model=CurriculumResponse)
def get_curriculum(
    curriculum_id: UUID, use_cases: CurriculumUseCasesDependency
) -> CurriculumResponse:
    item = unwrap_result(use_cases.get_curriculum.execute(str(curriculum_id)))
    return CurriculumResponse.model_validate(item)


@curriculum_router.patch(
    "/{curriculum_id}",
    response_model=CurriculumResponse,
    dependencies=_write_dependencies,
)
def update_curriculum(
    curriculum_id: UUID,
    body: UpdateCurriculumBody,
    use_cases: CurriculumUseCasesDependency,
) -> CurriculumResponse:
    item = unwrap_result(
        use_cases.update_curriculum.execute(
            UpdateCurriculumRequest(
                id=str(curriculum_id), **body.model_dump(exclude_unset=True)
            )
        )
    )
    return CurriculumResponse.model_validate(item)


@curriculum_router.delete(
    "/{curriculum_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_curriculum(
    curriculum_id: UUID, use_cases: CurriculumUseCasesDependency
) -> Response:
    unwrap_result(use_cases.delete_curriculum.execute(str(curriculum_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@curriculum_router.get(
    "/{curriculum_id}/courses", response_model=list[CurriculumCourseResponse]
)
def list_curriculum_courses(
    curriculum_id: UUID, use_cases: CurriculumUseCasesDependency
) -> list[CurriculumCourseResponse]:
    items = unwrap_result(use_cases.list_courses.execute(str(curriculum_id)))
    return [CurriculumCourseResponse.model_validate(item) for item in items]


@curriculum_router.post(
    "/{curriculum_id}/courses",
    response_model=CurriculumCourseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def add_curriculum_course(
    curriculum_id: UUID,
    body: AddCurriculumCourseBody,
    use_cases: CurriculumUseCasesDependency,
) -> CurriculumCourseResponse:
    item = unwrap_result(
        use_cases.add_course.execute(
            CurriculumCourseRequest(
                curriculum_id=str(curriculum_id),
                course_id=str(body.course_id),
                recommended_semester=body.recommended_semester,
                is_required=body.is_required,
                course_group=body.course_group,
            )
        )
    )
    return CurriculumCourseResponse.model_validate(item)


@curriculum_router.put(
    "/{curriculum_id}/courses/{course_id}",
    response_model=CurriculumCourseResponse,
    dependencies=_write_dependencies,
)
def update_curriculum_course(
    curriculum_id: UUID,
    course_id: UUID,
    body: UpdateCurriculumCourseBody,
    use_cases: CurriculumUseCasesDependency,
) -> CurriculumCourseResponse:
    item = unwrap_result(
        use_cases.update_course.execute(
            CurriculumCourseRequest(
                curriculum_id=str(curriculum_id),
                course_id=str(course_id),
                recommended_semester=body.recommended_semester,
                is_required=body.is_required,
                course_group=body.course_group,
            )
        )
    )
    return CurriculumCourseResponse.model_validate(item)


@curriculum_router.delete(
    "/{curriculum_id}/courses/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def remove_curriculum_course(
    curriculum_id: UUID, course_id: UUID, use_cases: CurriculumUseCasesDependency
) -> Response:
    unwrap_result(use_cases.remove_course.execute(str(curriculum_id), str(course_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
