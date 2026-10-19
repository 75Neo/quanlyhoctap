"""Application operations for this module."""

from dataclasses import dataclass

from app.modules.course_class.application.use_cases import (
    CreateAttendanceUseCase,
    CreateClassScheduleUseCase,
    CreateClassSessionUseCase,
    CreateCourseClassUseCase,
    CreateExamScheduleUseCase,
    CreateLessonPeriodUseCase,
    CreateRoomUseCase,
    CreateTeachingAssignmentUseCase,
    DeleteClassScheduleUseCase,
    DeleteClassSessionUseCase,
    DeleteCourseClassUseCase,
    DeleteExamScheduleUseCase,
    DeleteLessonPeriodUseCase,
    DeleteRoomUseCase,
    DeleteTeachingAssignmentUseCase,
    GetAttendanceUseCase,
    GetClassScheduleUseCase,
    GetClassSessionUseCase,
    GetCourseClassUseCase,
    GetExamScheduleUseCase,
    GetLessonPeriodUseCase,
    GetRoomUseCase,
    GetTeachingAssignmentUseCase,
    ListAttendanceRecordsUseCase,
    ListClassSchedulesUseCase,
    ListClassSessionsUseCase,
    ListCourseClassesUseCase,
    ListExamSchedulesUseCase,
    ListLessonPeriodsUseCase,
    ListRoomsUseCase,
    ListTeachingAssignmentsUseCase,
    UpdateAttendanceUseCase,
    UpdateClassScheduleUseCase,
    UpdateClassSessionUseCase,
    UpdateCourseClassUseCase,
    UpdateExamScheduleUseCase,
    UpdateLessonPeriodUseCase,
    UpdateRoomUseCase,
    UpdateTeachingAssignmentUseCase,
)


@dataclass(frozen=True, slots=True)
class RoomOperations:
    create: CreateRoomUseCase
    get: GetRoomUseCase
    list_page: ListRoomsUseCase
    update: UpdateRoomUseCase
    delete: DeleteRoomUseCase


@dataclass(frozen=True, slots=True)
class CourseClassOperations:
    create: CreateCourseClassUseCase
    get: GetCourseClassUseCase
    list_page: ListCourseClassesUseCase
    update: UpdateCourseClassUseCase
    delete: DeleteCourseClassUseCase


@dataclass(frozen=True, slots=True)
class TeachingAssignmentOperations:
    create: CreateTeachingAssignmentUseCase
    get: GetTeachingAssignmentUseCase
    list_page: ListTeachingAssignmentsUseCase
    update: UpdateTeachingAssignmentUseCase
    delete: DeleteTeachingAssignmentUseCase


@dataclass(frozen=True, slots=True)
class LessonPeriodOperations:
    create: CreateLessonPeriodUseCase
    get: GetLessonPeriodUseCase
    list_page: ListLessonPeriodsUseCase
    update: UpdateLessonPeriodUseCase
    delete: DeleteLessonPeriodUseCase


@dataclass(frozen=True, slots=True)
class ClassScheduleOperations:
    create: CreateClassScheduleUseCase
    get: GetClassScheduleUseCase
    list_page: ListClassSchedulesUseCase
    update: UpdateClassScheduleUseCase
    delete: DeleteClassScheduleUseCase


@dataclass(frozen=True, slots=True)
class ClassSessionOperations:
    create: CreateClassSessionUseCase
    get: GetClassSessionUseCase
    list_page: ListClassSessionsUseCase
    update: UpdateClassSessionUseCase
    delete: DeleteClassSessionUseCase


@dataclass(frozen=True, slots=True)
class ExamScheduleOperations:
    create: CreateExamScheduleUseCase
    get: GetExamScheduleUseCase
    list_page: ListExamSchedulesUseCase
    update: UpdateExamScheduleUseCase
    delete: DeleteExamScheduleUseCase


@dataclass(frozen=True, slots=True)
class AttendanceOperations:
    create: CreateAttendanceUseCase
    get: GetAttendanceUseCase
    list_page: ListAttendanceRecordsUseCase
    update: UpdateAttendanceUseCase
