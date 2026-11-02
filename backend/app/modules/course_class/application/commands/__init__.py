"""Commands handled by the course_class module, grouped per feature."""

from dataclasses import dataclass

from .attendance import CreateAttendanceHandler, UpdateAttendanceHandler
from .classes import (
    CreateCourseClassHandler,
    CreateTeachingAssignmentHandler,
    DeleteCourseClassHandler,
    DeleteTeachingAssignmentHandler,
    UpdateCourseClassHandler,
    UpdateTeachingAssignmentHandler,
)
from .rooms import CreateRoomHandler, DeleteRoomHandler, UpdateRoomHandler
from .schedules import (
    CreateClassScheduleHandler,
    CreateClassSessionHandler,
    CreateExamScheduleHandler,
    CreateLessonPeriodHandler,
    DeleteClassScheduleHandler,
    DeleteClassSessionHandler,
    DeleteExamScheduleHandler,
    DeleteLessonPeriodHandler,
    UpdateClassScheduleHandler,
    UpdateClassSessionHandler,
    UpdateExamScheduleHandler,
    UpdateLessonPeriodHandler,
)


@dataclass(frozen=True, slots=True)
class RoomCommands:
    create: CreateRoomHandler
    update: UpdateRoomHandler
    delete: DeleteRoomHandler


@dataclass(frozen=True, slots=True)
class CourseClassCommands:
    create: CreateCourseClassHandler
    update: UpdateCourseClassHandler
    delete: DeleteCourseClassHandler


@dataclass(frozen=True, slots=True)
class TeachingAssignmentCommands:
    create: CreateTeachingAssignmentHandler
    update: UpdateTeachingAssignmentHandler
    delete: DeleteTeachingAssignmentHandler


@dataclass(frozen=True, slots=True)
class LessonPeriodCommands:
    create: CreateLessonPeriodHandler
    update: UpdateLessonPeriodHandler
    delete: DeleteLessonPeriodHandler


@dataclass(frozen=True, slots=True)
class ClassScheduleCommands:
    create: CreateClassScheduleHandler
    update: UpdateClassScheduleHandler
    delete: DeleteClassScheduleHandler


@dataclass(frozen=True, slots=True)
class ClassSessionCommands:
    create: CreateClassSessionHandler
    update: UpdateClassSessionHandler
    delete: DeleteClassSessionHandler


@dataclass(frozen=True, slots=True)
class ExamScheduleCommands:
    create: CreateExamScheduleHandler
    update: UpdateExamScheduleHandler
    delete: DeleteExamScheduleHandler


@dataclass(frozen=True, slots=True)
class AttendanceCommands:
    create: CreateAttendanceHandler
    update: UpdateAttendanceHandler


__all__ = [
    "AttendanceCommands",
    "ClassScheduleCommands",
    "ClassSessionCommands",
    "CourseClassCommands",
    "ExamScheduleCommands",
    "LessonPeriodCommands",
    "RoomCommands",
    "TeachingAssignmentCommands",
]
