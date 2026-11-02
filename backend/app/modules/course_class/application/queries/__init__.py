"""Queries handled by the course_class module, grouped per feature."""

from dataclasses import dataclass

from .attendance import GetAttendanceHandler, ListAttendanceRecordsHandler
from .classes import (
    GetCourseClassHandler,
    GetTeachingAssignmentHandler,
    ListCourseClassesHandler,
    ListTeachingAssignmentsHandler,
)
from .rooms import GetRoomHandler, ListRoomsHandler
from .schedules import (
    GetClassScheduleHandler,
    GetClassSessionHandler,
    GetExamScheduleHandler,
    GetLessonPeriodHandler,
    ListClassSchedulesHandler,
    ListClassSessionsHandler,
    ListExamSchedulesHandler,
    ListLessonPeriodsHandler,
)


@dataclass(frozen=True, slots=True)
class RoomQueries:
    get: GetRoomHandler
    list_page: ListRoomsHandler


@dataclass(frozen=True, slots=True)
class CourseClassQueries:
    get: GetCourseClassHandler
    list_page: ListCourseClassesHandler


@dataclass(frozen=True, slots=True)
class TeachingAssignmentQueries:
    get: GetTeachingAssignmentHandler
    list_page: ListTeachingAssignmentsHandler


@dataclass(frozen=True, slots=True)
class LessonPeriodQueries:
    get: GetLessonPeriodHandler
    list_page: ListLessonPeriodsHandler


@dataclass(frozen=True, slots=True)
class ClassScheduleQueries:
    get: GetClassScheduleHandler
    list_page: ListClassSchedulesHandler


@dataclass(frozen=True, slots=True)
class ClassSessionQueries:
    get: GetClassSessionHandler
    list_page: ListClassSessionsHandler


@dataclass(frozen=True, slots=True)
class ExamScheduleQueries:
    get: GetExamScheduleHandler
    list_page: ListExamSchedulesHandler


@dataclass(frozen=True, slots=True)
class AttendanceQueries:
    get: GetAttendanceHandler
    list_page: ListAttendanceRecordsHandler


__all__ = [
    "AttendanceQueries",
    "ClassScheduleQueries",
    "ClassSessionQueries",
    "CourseClassQueries",
    "ExamScheduleQueries",
    "LessonPeriodQueries",
    "RoomQueries",
    "TeachingAssignmentQueries",
]
