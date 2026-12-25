"""Opt-in PostgreSQL integration checks for class creation and filtering.

Run with RUN_BACKEND_INTEGRATION=1. All writes are rolled back by the outer
connection transaction, including repository commits made within savepoints.
"""

import os
from datetime import UTC, date, datetime, time
from uuid import UUID, uuid4

import pytest
from sqlmodel import Session, col, func, select

from app.core.config import app_config
from app.core.database import create_database_engine
from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.types import (
    CourseClassStatus,
    GradingStatus,
    RoomStatus,
)
from app.modules.course_class.infrastructure.adapters.schedule_validation import (
    validate_class_schedule,
)
from app.modules.course_class.infrastructure.persistence.models import (
    SqlModelClassSchedule,
    SqlModelCourseClass,
    SqlModelLessonPeriod,
    SqlModelRoom,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.grading.infrastructure.adapters.default_components import (
    stage_default_components,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_BACKEND_INTEGRATION") != "1",
    reason="Set RUN_BACKEND_INTEGRATION=1 to test against local PostgreSQL",
)


@pytest.fixture
def db():
    engine = create_database_engine(str(app_config.database_url))
    with engine.connect() as connection:
        outer_transaction = connection.begin()
        try:
            with Session(
                bind=connection, join_transaction_mode="create_savepoint"
            ) as session:
                yield session
        finally:
            outer_transaction.rollback()
    engine.dispose()


def _class(
    *, course_id: UUID | None = None, semester_id: UUID | None = None
) -> CourseClass:
    now = datetime.now(UTC)
    return CourseClass(
        id=str(uuid4()),
        course_id=str(course_id or uuid4()),
        semester_id=str(semester_id or uuid4()),
        class_code="TEST-" + uuid4().hex[:20],
        capacity=30,
        status=CourseClassStatus.DRAFT,
        grading_status=GradingStatus.DRAFT,
        finalized_by=None,
        finalized_at=None,
        created_at=now,
        updated_at=now,
    )


def _schedule_room_and_periods(db: Session, course_class_id: str) -> ClassSchedule:
    room_id = uuid4()
    db.add(
        SqlModelRoom(
            id=room_id,
            code="T-" + uuid4().hex[:15],
            building="Integration test",
            capacity=50,
            status=RoomStatus.AVAILABLE,
        )
    )
    for number, start, end in ((30000, time(8), time(9)), (30001, time(9), time(10))):
        db.add(
            SqlModelLessonPeriod(
                period_no=number,
                name=f"Integration {number}",
                start_time=start,
                end_time=end,
            )
        )
    db.flush()
    return ClassSchedule(
        id=str(uuid4()),
        course_class_id=course_class_id,
        room_id=str(room_id),
        day_of_week=1,
        start_period_no=30000,
        end_period_no=30001,
        start_date=date(2026, 10, 19),
        end_date=date(2026, 12, 14),
    )


def test_atomic_creation_stages_schedules_and_default_grades(db: Session):
    entity = _class()
    schedule = _schedule_room_and_periods(db, entity.id)
    repo = SqlModelCourseClassRepository(
        db,
        stage_defaults=stage_default_components,
        validate_schedule=validate_class_schedule,
    )

    created = repo.add_with_schedules(entity, [schedule])

    assert created.id == entity.id
    assert db.get(SqlModelClassSchedule, UUID(schedule.id)) is not None
    assert (
        db.exec(
            select(func.count())
            .select_from(SqlModelGradeComponent)
            .where(col(SqlModelGradeComponent.course_class_id) == UUID(entity.id))
        ).one()
        > 0
    )
    assert repo.count(entity.course_id, entity.semester_id, "DRAFT", "test-") == 1
    assert [
        item.id
        for item in repo.list_page(
            1, 10, entity.course_id, entity.semester_id, "DRAFT", "TEST-"
        )
    ] == [entity.id]
    assert repo.count(entity.course_id, entity.semester_id, "OPEN", "TEST-") == 0
    assert repo.count(str(uuid4()), entity.semester_id, "DRAFT", "TEST-") == 0


def test_bad_second_schedule_rolls_back_everything(db: Session):
    entity = _class()
    schedule = _schedule_room_and_periods(db, entity.id)
    conflicting_schedule = ClassSchedule(
        id=str(uuid4()),
        course_class_id=schedule.course_class_id,
        room_id=schedule.room_id,
        day_of_week=schedule.day_of_week,
        start_period_no=schedule.start_period_no,
        end_period_no=schedule.end_period_no,
        start_date=schedule.start_date,
        end_date=schedule.end_date,
    )
    repo = SqlModelCourseClassRepository(
        db,
        stage_defaults=stage_default_components,
        validate_schedule=validate_class_schedule,
    )

    with pytest.raises(ValueError, match="already has a class schedule"):
        repo.add_with_schedules(entity, [schedule, conflicting_schedule])

    assert db.get(SqlModelCourseClass, UUID(entity.id)) is None
    assert db.get(SqlModelClassSchedule, UUID(schedule.id)) is None
    assert (
        db.exec(
            select(func.count())
            .select_from(SqlModelGradeComponent)
            .where(col(SqlModelGradeComponent.course_class_id) == UUID(entity.id))
        ).one()
        == 0
    )
