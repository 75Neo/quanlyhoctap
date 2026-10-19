"""Composition of grading use cases."""

from sqlmodel import Session

from app.modules.course_class.infrastructure.adapters.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.grading.application.contracts.operations import (
    GradeComponentOperations,
    GradeOperations,
)
from app.modules.grading.application.use_cases import (
    CreateGradeComponentUseCase,
    CreateGradeUseCase,
    DeleteGradeComponentUseCase,
    DeleteGradeUseCase,
    FinalizeGradesUseCase,
    GetGradeComponentUseCase,
    GetGradeUseCase,
    ListGradeComponentsUseCase,
    ListGradesUseCase,
    UpdateGradeComponentUseCase,
    UpdateGradeUseCase,
)
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)
from app.modules.grading.infrastructure.adapters.grade_finalization import (
    SqlModelGradeFinalizationGateway,
)
from app.modules.grading.infrastructure.adapters.reference_validation import (
    lecturer_can_read_grade,
    validate_grade,
    validate_grade_component,
)
from app.modules.grading.infrastructure.persistence.repositories.sqlmodel_grade_component_repository import (
    SqlModelGradeComponentRepository,
)
from app.modules.grading.infrastructure.persistence.repositories.sqlmodel_grade_repository import (
    SqlModelGradeRepository,
)


def build_grade_component_use_cases(session: Session) -> GradeComponentOperations:
    repository = SqlModelGradeComponentRepository(session)
    grading = SqlModelGradingDependencies(session)
    classes = SqlModelCourseClassDependencies(session)

    def component_has_dependencies(component_id: str) -> bool:
        if grading.has_component(component_id):
            return True
        component = repository.get_by_id(component_id)
        return component is not None and classes.is_finalized(component.course_class_id)

    return GradeComponentOperations(
        create=CreateGradeComponentUseCase(
            repository, lambda values: validate_grade_component(session, values)
        ),
        get=GetGradeComponentUseCase(repository),
        list_page=ListGradeComponentsUseCase(repository),
        update=UpdateGradeComponentUseCase(
            repository, lambda values: validate_grade_component(session, values)
        ),
        delete=DeleteGradeComponentUseCase(repository, component_has_dependencies),
    )


def build_grade_use_cases(session: Session) -> GradeOperations:
    repository = SqlModelGradeRepository(session)
    return GradeOperations(
        create=CreateGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        get=GetGradeUseCase(
            repository,
            lambda enrollment_id, lecturer_id: lecturer_can_read_grade(
                session, enrollment_id, lecturer_id
            ),
        ),
        list_page=ListGradesUseCase(repository),
        update=UpdateGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        delete=DeleteGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        finalize=FinalizeGradesUseCase(SqlModelGradeFinalizationGateway(session)),
    )
