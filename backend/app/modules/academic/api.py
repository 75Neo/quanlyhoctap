"""Public interface of the academic module (calendar, courses, curriculums).

Other modules import from here only; everything else in the package is private.
Persistence models are exported solely for read-side SQL queries in other modules.
"""

from app.modules.academic.application.queries.calendar.get_semester import (
    GetSemester,
    GetSemesterHandler,
)
from app.modules.academic.application.queries.courses.get_course import (
    GetCourse,
    GetCourseHandler,
)
from app.modules.academic.application.queries.curriculums.get_curriculum import (
    GetCurriculum,
    GetCurriculumHandler,
)
from app.modules.academic.domain.types import CourseStatus
from app.modules.academic.infrastructure.persistence.models.sqlmodel_course import (
    SqlModelCourse,
)
from app.modules.academic.infrastructure.persistence.models.sqlmodel_course_prerequisite import (
    SqlModelCoursePrerequisite,
)
from app.modules.academic.infrastructure.persistence.models.sqlmodel_curriculum import (
    SqlModelCurriculum,
)
from app.modules.academic.infrastructure.persistence.models.sqlmodel_curriculum_course import (
    SqlModelCurriculumCourse,
)

__all__ = [
    "CourseStatus",
    "GetCourse",
    "GetCourseHandler",
    "GetCurriculum",
    "GetCurriculumHandler",
    "GetSemester",
    "GetSemesterHandler",
    "SqlModelCourse",
    "SqlModelCoursePrerequisite",
    "SqlModelCurriculum",
    "SqlModelCurriculumCourse",
]
