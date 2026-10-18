"""Valid domain objects shared by behavioral unit tests."""

from datetime import UTC, date, datetime

from app.modules.academic_calendar.domain.entities import AcademicYear, Semester
from app.modules.academic_calendar.domain.enums import (
    AcademicYearStatus,
    SemesterStatus,
)
from app.modules.course.domain.entities import Course
from app.modules.course.domain.enums import CourseStatus
from app.modules.curriculum.domain.entities import Curriculum, CurriculumCourse
from app.modules.curriculum.domain.enums import CurriculumStatus

YEAR_ID = "11111111-1111-4111-8111-111111111111"
SEMESTER_ID = "22222222-2222-4222-8222-222222222222"
COURSE_ID = "33333333-3333-4333-8333-333333333333"
OTHER_COURSE_ID = "44444444-4444-4444-8444-444444444444"
CURRICULUM_ID = "55555555-5555-4555-8555-555555555555"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def make_year(
    *,
    status: AcademicYearStatus = AcademicYearStatus.PLANNED,
    start_date: date = date(2026, 9, 1),
    end_date: date = date(2027, 8, 31),
) -> AcademicYear:
    return AcademicYear(YEAR_ID, "2026-2027", 2026, 2027, start_date, end_date, status)


def make_semester(
    *,
    status: SemesterStatus = SemesterStatus.PLANNED,
    start_date: date = date(2026, 9, 1),
    end_date: date = date(2027, 1, 31),
) -> Semester:
    return Semester(SEMESTER_ID, YEAR_ID, 1, "Semester 1", start_date, end_date, status)


def make_course(
    *,
    id: str = COURSE_ID,
    code: str = "MATH101",
    credits: int = 3,
    status: CourseStatus = CourseStatus.ACTIVE,
) -> Course:
    return Course(id, code, "Calculus", credits, "Foundation", status, NOW, NOW)


def make_curriculum(
    *,
    status: CurriculumStatus = CurriculumStatus.DRAFT,
    total_credits: int = 0,
) -> Curriculum:
    return Curriculum(
        CURRICULUM_ID, "CS26", "Computer Science", 1, total_credits, status, NOW, NOW
    )


def make_link(
    *,
    course_id: str = COURSE_ID,
    recommended_semester: int = 1,
) -> CurriculumCourse:
    return CurriculumCourse(
        CURRICULUM_ID, course_id, recommended_semester, True, "CORE"
    )
