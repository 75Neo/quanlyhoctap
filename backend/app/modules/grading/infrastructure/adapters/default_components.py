"""Stage default assessment components in the course class transaction."""

from uuid import UUID, uuid4

from sqlmodel import Session, col, select

from app.modules.grading.domain.types.grading_scale import DEFAULT_COMPONENTS, MAX_SCORE
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)


def stage_default_components(session: Session, course_class_id: UUID) -> None:
    session.add_all(
        [
            SqlModelGradeComponent(
                id=uuid4(),
                course_class_id=course_class_id,
                name=name,
                weight=weight,
                max_score=MAX_SCORE,
                display_order=index,
            )
            for index, (name, weight) in enumerate(DEFAULT_COMPONENTS, start=1)
        ]
    )


def remove_class_components(session: Session, course_class_id: UUID) -> None:
    components = session.exec(
        select(SqlModelGradeComponent).where(
            col(SqlModelGradeComponent.course_class_id) == course_class_id
        )
    ).all()
    for component in components:
        session.delete(component)
