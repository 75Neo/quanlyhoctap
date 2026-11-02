"""Builds the module's command and query bundles from concrete adapters."""

from redis import Redis
from sqlmodel import Session

from app.modules.course_class.api import SqlModelCourseClassDependencies
from app.modules.grading.application.commands import (
    GradeCommands,
    GradeComponentCommands,
    GradeImportCommands,
)
from app.modules.grading.application.commands.grade_components.create_grade_component import (
    CreateGradeComponentHandler,
)
from app.modules.grading.application.commands.grade_components.delete_grade_component import (
    DeleteGradeComponentHandler,
)
from app.modules.grading.application.commands.grade_components.update_grade_component import (
    UpdateGradeComponentHandler,
)
from app.modules.grading.application.commands.grades.create_grade import (
    CreateGradeHandler,
)
from app.modules.grading.application.commands.grades.delete_grade import (
    DeleteGradeHandler,
)
from app.modules.grading.application.commands.grades.finalize_grades import (
    FinalizeGradesHandler,
)
from app.modules.grading.application.commands.grades.update_grade import (
    UpdateGradeHandler,
)
from app.modules.grading.application.commands.imports.confirm_grade_import import (
    ConfirmGradeImportHandler,
)
from app.modules.grading.application.commands.imports.preview_grade_import import (
    PreviewGradeImportHandler,
)
from app.modules.grading.application.queries import (
    GradeComponentQueries,
    GradeImportQueries,
    GradeQueries,
)
from app.modules.grading.application.queries.grade_components.get_grade_component import (
    GetGradeComponentHandler,
)
from app.modules.grading.application.queries.grade_components.list_grade_components import (
    ListGradeComponentsHandler,
)
from app.modules.grading.application.queries.grades.get_grade import GetGradeHandler
from app.modules.grading.application.queries.grades.list_grades import ListGradesHandler
from app.modules.grading.application.queries.imports.get_grade_import_template import (
    GetGradeImportTemplateHandler,
)
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)
from app.modules.grading.infrastructure.adapters.grade_finalization import (
    SqlModelGradeFinalizationGateway,
)
from app.modules.grading.infrastructure.adapters.grade_import import (
    SqlModelGradeImportGateway,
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


def build_grade_component_commands(session: Session) -> GradeComponentCommands:
    repository = SqlModelGradeComponentRepository(session)
    grading = SqlModelGradingDependencies(session)
    classes = SqlModelCourseClassDependencies(session)

    def component_has_dependencies(component_id: str) -> bool:
        if grading.has_component(component_id):
            return True
        component = repository.get_by_id(component_id)
        return component is not None and classes.is_finalized(component.course_class_id)

    return GradeComponentCommands(
        create=CreateGradeComponentHandler(
            repository, lambda values: validate_grade_component(session, values)
        ),
        update=UpdateGradeComponentHandler(
            repository, lambda values: validate_grade_component(session, values)
        ),
        delete=DeleteGradeComponentHandler(repository, component_has_dependencies),
    )


def build_grade_component_queries(session: Session) -> GradeComponentQueries:
    repository = SqlModelGradeComponentRepository(session)

    return GradeComponentQueries(
        get=GetGradeComponentHandler(repository),
        list_page=ListGradeComponentsHandler(repository),
    )


def build_grade_commands(session: Session) -> GradeCommands:
    repository = SqlModelGradeRepository(session)
    return GradeCommands(
        create=CreateGradeHandler(
            repository, lambda values: validate_grade(session, values)
        ),
        update=UpdateGradeHandler(
            repository, lambda values: validate_grade(session, values)
        ),
        delete=DeleteGradeHandler(
            repository, lambda values: validate_grade(session, values)
        ),
        finalize=FinalizeGradesHandler(SqlModelGradeFinalizationGateway(session)),
    )


def build_grade_queries(session: Session) -> GradeQueries:
    repository = SqlModelGradeRepository(session)
    return GradeQueries(
        get=GetGradeHandler(
            repository,
            lambda enrollment_id, lecturer_id: lecturer_can_read_grade(
                session, enrollment_id, lecturer_id
            ),
        ),
        list_page=ListGradesHandler(repository),
    )


def build_grade_import_commands(session: Session, redis: Redis) -> GradeImportCommands:
    gateway = SqlModelGradeImportGateway(session, redis)
    return GradeImportCommands(
        preview=PreviewGradeImportHandler(gateway),
        confirm=ConfirmGradeImportHandler(gateway),
    )


def build_grade_import_queries(session: Session, redis: Redis) -> GradeImportQueries:
    return GradeImportQueries(
        template=GetGradeImportTemplateHandler(
            SqlModelGradeImportGateway(session, redis)
        )
    )
