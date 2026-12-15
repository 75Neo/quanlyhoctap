from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.commands.curriculums.add_curriculum_course import (
    AddCurriculumCourse,
)
from app.modules.academic.application.commands.curriculums.create_curriculum import (
    CreateCurriculum,
)
from app.modules.academic.application.commands.curriculums.delete_curriculum import (
    DeleteCurriculum,
)
from app.modules.academic.application.commands.curriculums.remove_curriculum_course import (
    RemoveCurriculumCourse,
)
from app.modules.academic.application.commands.curriculums.update_curriculum import (
    UpdateCurriculum,
)
from app.modules.academic.application.commands.curriculums.update_curriculum_course import (
    UpdateCurriculumCourse,
)
from app.modules.academic.application.queries.curriculums.get_curriculum import (
    GetCurriculum,
)
from app.modules.academic.application.queries.curriculums.list_curriculum_courses import (
    ListCurriculumCourses,
)
from app.modules.academic.application.queries.curriculums.list_curriculums import (
    ListCurriculums,
)
from app.modules.academic.domain.types import CurriculumStatus
from app.modules.academic.presentation.http.curriculums.errors import unwrap_result
from app.modules.academic.presentation.http.curriculums.schemas import (
    AddCurriculumCourseBody,
    CreateCurriculumBody,
    CurriculumCourseResponse,
    CurriculumListResponse,
    CurriculumResponse,
    UpdateCurriculumBody,
    UpdateCurriculumCourseBody,
)
from app.modules.academic.presentation.http.dependencies import (
    CreateCurriculumDependency,
    CurriculumCommandsDependency,
    CurriculumQueriesDependency,
)
from app.modules.auth.api import Role
from app.modules.auth.http_api import (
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
    body: CreateCurriculumBody, handler: CreateCurriculumDependency
) -> CurriculumResponse:
    curriculum = unwrap_result(
        handler.handle(CreateCurriculum(code=body.code, name=body.name))
    )
    return CurriculumResponse.model_validate(curriculum)


@curriculum_router.get("", response_model=CurriculumListResponse)
def list_curriculums(
    queries: CurriculumQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[CurriculumStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, max_length=200),
) -> CurriculumListResponse:
    listed = queries.list_curriculums.handle(
        ListCurriculums(page, limit, status_filter, search)
    )
    return CurriculumListResponse(
        items=[CurriculumResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@curriculum_router.get("/{curriculum_id}", response_model=CurriculumResponse)
def get_curriculum(
    curriculum_id: UUID, queries: CurriculumQueriesDependency
) -> CurriculumResponse:
    item = unwrap_result(
        queries.get_curriculum.handle(GetCurriculum(str(curriculum_id)))
    )
    return CurriculumResponse.model_validate(item)


@curriculum_router.patch(
    "/{curriculum_id}",
    response_model=CurriculumResponse,
    dependencies=_write_dependencies,
)
def update_curriculum(
    curriculum_id: UUID,
    body: UpdateCurriculumBody,
    commands: CurriculumCommandsDependency,
) -> CurriculumResponse:
    item = unwrap_result(
        commands.update_curriculum.handle(
            UpdateCurriculum(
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
    curriculum_id: UUID, commands: CurriculumCommandsDependency
) -> Response:
    unwrap_result(
        commands.delete_curriculum.handle(DeleteCurriculum(str(curriculum_id)))
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@curriculum_router.get(
    "/{curriculum_id}/courses", response_model=list[CurriculumCourseResponse]
)
def list_curriculum_courses(
    curriculum_id: UUID, queries: CurriculumQueriesDependency
) -> list[CurriculumCourseResponse]:
    items = unwrap_result(
        queries.list_courses.handle(ListCurriculumCourses(str(curriculum_id)))
    )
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
    commands: CurriculumCommandsDependency,
) -> CurriculumCourseResponse:
    item = unwrap_result(
        commands.add_course.handle(
            AddCurriculumCourse(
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
    commands: CurriculumCommandsDependency,
) -> CurriculumCourseResponse:
    item = unwrap_result(
        commands.update_course.handle(
            UpdateCurriculumCourse(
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
    curriculum_id: UUID, course_id: UUID, commands: CurriculumCommandsDependency
) -> Response:
    unwrap_result(
        commands.remove_course.handle(
            RemoveCurriculumCourse(str(curriculum_id), str(course_id))
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
