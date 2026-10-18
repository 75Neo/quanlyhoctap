"""ORM/domain round trips and corrupt-record handling without a database."""

import pytest
from app.modules.academic_calendar.infrastructure.persistence.mappers.sqlmodel_academic_year_mapper import (
    SqlModelAcademicYearMapper,
)
from app.modules.academic_calendar.infrastructure.persistence.mappers.sqlmodel_semester_mapper import (
    SqlModelSemesterMapper,
)
from app.modules.course.domain.entities import CoursePrerequisite
from app.modules.course.infrastructure.persistence.mappers.sqlmodel_course_mapper import (
    SqlModelCourseMapper,
)
from app.modules.course.infrastructure.persistence.mappers.sqlmodel_course_prerequisite_mapper import (
    SqlModelCoursePrerequisiteMapper,
)
from app.modules.curriculum.infrastructure.persistence.mappers.sqlmodel_curriculum_course_mapper import (
    SqlModelCurriculumCourseMapper,
)
from app.modules.curriculum.infrastructure.persistence.mappers.sqlmodel_curriculum_mapper import (
    SqlModelCurriculumMapper,
)
from tests.factories import (
    COURSE_ID,
    OTHER_COURSE_ID,
    make_course,
    make_curriculum,
    make_link,
    make_semester,
    make_year,
)


def test_academic_year_mapper_round_trips_and_rejects_corruption() -> None:
    year = make_year()
    model = SqlModelAcademicYearMapper.to_model(year)
    assert SqlModelAcademicYearMapper.to_domain(model) == year

    model.code = "invalid"
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelAcademicYearMapper.to_domain(model)


def test_semester_mapper_round_trips_and_rejects_corruption() -> None:
    semester = make_semester()
    model = SqlModelSemesterMapper.to_model(semester)
    assert SqlModelSemesterMapper.to_domain(model) == semester

    model.semester_no = 0
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelSemesterMapper.to_domain(model)


def test_course_mapper_round_trips_and_rejects_corruption() -> None:
    course = make_course()
    model = SqlModelCourseMapper.to_model(course)
    assert SqlModelCourseMapper.to_domain(model) == course

    model.credits = -3
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelCourseMapper.to_domain(model)


def test_prerequisite_mapper_round_trips_and_rejects_corruption() -> None:
    prerequisite = CoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")
    model = SqlModelCoursePrerequisiteMapper.to_model(prerequisite)
    assert SqlModelCoursePrerequisiteMapper.to_domain(model) == prerequisite

    model.minimum_grade = ""
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelCoursePrerequisiteMapper.to_domain(model)


def test_curriculum_mapper_round_trips_and_rejects_corruption() -> None:
    curriculum = make_curriculum()
    model = SqlModelCurriculumMapper.to_model(curriculum)
    assert SqlModelCurriculumMapper.to_domain(model) == curriculum

    model.version_no = 0
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelCurriculumMapper.to_domain(model)


def test_curriculum_course_mapper_round_trips_and_rejects_corruption() -> None:
    link = make_link()
    model = SqlModelCurriculumCourseMapper.to_model(link)
    assert SqlModelCurriculumCourseMapper.to_domain(model) == link

    model.recommended_semester = 0
    with pytest.raises(RuntimeError, match="Persisted entity violates domain rules"):
        SqlModelCurriculumCourseMapper.to_domain(model)
