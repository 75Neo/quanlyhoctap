from fastapi import APIRouter, Depends, status

from app.modules.auth.domain.enums import Role
from app.modules.auth.presentation.http.dependencies import (
    require_roles,
    verify_request_origin,
)
from app.modules.curriculum.application.dto import CreateCurriculumRequest

from .dependencies import CreateCurriculumDependency
from .errors import unwrap_result
from .schemas import CreateCurriculumBody, CurriculumResponse

curriculum_router = APIRouter(
    prefix="/curriculums",
    tags=["Curriculums"],
    dependencies=[Depends(verify_request_origin)],
)


@curriculum_router.post(
    "",
    response_model=CurriculumResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(Role.ACADEMIC_AFFAIRS))],
)
def create_curriculum(
    body: CreateCurriculumBody, use_case: CreateCurriculumDependency
) -> CurriculumResponse:
    curriculum = unwrap_result(
        use_case.execute(CreateCurriculumRequest(code=body.code, name=body.name))
    )
    return CurriculumResponse.model_validate(curriculum)
