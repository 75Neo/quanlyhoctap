"""Public interface of the course_class module (classes, schedules, rooms, attendance).

Other modules import from here only; everything else in the package is private.
Persistence models are exported solely for read-side SQL queries in other modules.
"""

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.adapters.attendance_dependency_queries import (
    SqlModelAttendanceDependencies,
)
from app.modules.course_class.infrastructure.adapters.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.course_class.infrastructure.adapters.schedule_dependency_queries import (
    SqlModelScheduleDependencies,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_course_class_mapper import (
    SqlModelCourseClassMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_attendance import (
    SqlModelAttendance,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)

__all__ = [
    "CourseClass",
    "CourseClassStatus",
    "GradingStatus",
    "SqlModelAttendance",
    "SqlModelAttendanceDependencies",
    "SqlModelClassSchedule",
    "SqlModelClassSession",
    "SqlModelCourseClass",
    "SqlModelCourseClassDependencies",
    "SqlModelCourseClassMapper",
    "SqlModelCourseClassRepository",
    "SqlModelExamSchedule",
    "SqlModelScheduleDependencies",
    "SqlModelTeachingAssignment",
    "SqlModelTeachingAssignmentRepository",
]
