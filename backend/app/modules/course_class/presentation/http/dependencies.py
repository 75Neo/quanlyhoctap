"""FastAPI dependencies that hand routers the module's command and query bundles."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.course_class.application.commands import (
    AttendanceCommands,
    ClassScheduleCommands,
    ClassSessionCommands,
    CourseClassCommands,
    ExamScheduleCommands,
    LessonPeriodCommands,
    RoomCommands,
    TeachingAssignmentCommands,
)
from app.modules.course_class.application.queries import (
    AttendanceQueries,
    ClassScheduleQueries,
    ClassSessionQueries,
    CourseClassQueries,
    ExamScheduleQueries,
    LessonPeriodQueries,
    RoomQueries,
    TeachingAssignmentQueries,
)


def get_room_commands(
    container: ContainerDependency, session: SessionDependency
) -> RoomCommands:
    return container.room_commands(session)


RoomCommandsDependency = Annotated[RoomCommands, Depends(get_room_commands)]


def get_room_queries(
    container: ContainerDependency, session: SessionDependency
) -> RoomQueries:
    return container.room_queries(session)


RoomQueriesDependency = Annotated[RoomQueries, Depends(get_room_queries)]


def get_course_class_commands(
    container: ContainerDependency, session: SessionDependency
) -> CourseClassCommands:
    return container.course_class_commands(session)


CourseClassCommandsDependency = Annotated[
    CourseClassCommands, Depends(get_course_class_commands)
]


def get_course_class_queries(
    container: ContainerDependency, session: SessionDependency
) -> CourseClassQueries:
    return container.course_class_queries(session)


CourseClassQueriesDependency = Annotated[
    CourseClassQueries, Depends(get_course_class_queries)
]


def get_teaching_assignment_commands(
    container: ContainerDependency, session: SessionDependency
) -> TeachingAssignmentCommands:
    return container.teaching_assignment_commands(session)


TeachingAssignmentCommandsDependency = Annotated[
    TeachingAssignmentCommands, Depends(get_teaching_assignment_commands)
]


def get_teaching_assignment_queries(
    container: ContainerDependency, session: SessionDependency
) -> TeachingAssignmentQueries:
    return container.teaching_assignment_queries(session)


TeachingAssignmentQueriesDependency = Annotated[
    TeachingAssignmentQueries, Depends(get_teaching_assignment_queries)
]


def get_lesson_period_commands(
    container: ContainerDependency, session: SessionDependency
) -> LessonPeriodCommands:
    return container.lesson_period_commands(session)


LessonPeriodCommandsDependency = Annotated[
    LessonPeriodCommands, Depends(get_lesson_period_commands)
]


def get_lesson_period_queries(
    container: ContainerDependency, session: SessionDependency
) -> LessonPeriodQueries:
    return container.lesson_period_queries(session)


LessonPeriodQueriesDependency = Annotated[
    LessonPeriodQueries, Depends(get_lesson_period_queries)
]


def get_class_schedule_commands(
    container: ContainerDependency, session: SessionDependency
) -> ClassScheduleCommands:
    return container.class_schedule_commands(session)


ClassScheduleCommandsDependency = Annotated[
    ClassScheduleCommands, Depends(get_class_schedule_commands)
]


def get_class_schedule_queries(
    container: ContainerDependency, session: SessionDependency
) -> ClassScheduleQueries:
    return container.class_schedule_queries(session)


ClassScheduleQueriesDependency = Annotated[
    ClassScheduleQueries, Depends(get_class_schedule_queries)
]


def get_class_session_commands(
    container: ContainerDependency, session: SessionDependency
) -> ClassSessionCommands:
    return container.class_session_commands(session)


ClassSessionCommandsDependency = Annotated[
    ClassSessionCommands, Depends(get_class_session_commands)
]


def get_class_session_queries(
    container: ContainerDependency, session: SessionDependency
) -> ClassSessionQueries:
    return container.class_session_queries(session)


ClassSessionQueriesDependency = Annotated[
    ClassSessionQueries, Depends(get_class_session_queries)
]


def get_exam_schedule_commands(
    container: ContainerDependency, session: SessionDependency
) -> ExamScheduleCommands:
    return container.exam_schedule_commands(session)


ExamScheduleCommandsDependency = Annotated[
    ExamScheduleCommands, Depends(get_exam_schedule_commands)
]


def get_exam_schedule_queries(
    container: ContainerDependency, session: SessionDependency
) -> ExamScheduleQueries:
    return container.exam_schedule_queries(session)


ExamScheduleQueriesDependency = Annotated[
    ExamScheduleQueries, Depends(get_exam_schedule_queries)
]


def get_attendance_commands(
    container: ContainerDependency, session: SessionDependency
) -> AttendanceCommands:
    return container.attendance_commands(session)


AttendanceCommandsDependency = Annotated[
    AttendanceCommands, Depends(get_attendance_commands)
]


def get_attendance_queries(
    container: ContainerDependency, session: SessionDependency
) -> AttendanceQueries:
    return container.attendance_queries(session)


AttendanceQueriesDependency = Annotated[
    AttendanceQueries, Depends(get_attendance_queries)
]


__all__ = [
    "AttendanceCommandsDependency",
    "AttendanceQueriesDependency",
    "ClassScheduleCommandsDependency",
    "ClassScheduleQueriesDependency",
    "ClassSessionCommandsDependency",
    "ClassSessionQueriesDependency",
    "CourseClassCommandsDependency",
    "CourseClassQueriesDependency",
    "ExamScheduleCommandsDependency",
    "ExamScheduleQueriesDependency",
    "LessonPeriodCommandsDependency",
    "LessonPeriodQueriesDependency",
    "RoomCommandsDependency",
    "RoomQueriesDependency",
    "TeachingAssignmentCommandsDependency",
    "TeachingAssignmentQueriesDependency",
    "get_attendance_commands",
    "get_attendance_queries",
    "get_class_schedule_commands",
    "get_class_schedule_queries",
    "get_class_session_commands",
    "get_class_session_queries",
    "get_course_class_commands",
    "get_course_class_queries",
    "get_exam_schedule_commands",
    "get_exam_schedule_queries",
    "get_lesson_period_commands",
    "get_lesson_period_queries",
    "get_room_commands",
    "get_room_queries",
    "get_teaching_assignment_commands",
    "get_teaching_assignment_queries",
]
