"""Builds the module's command and query bundles from concrete adapters."""

from sqlmodel import Session

from app.modules.academic.api import GetCourseHandler, GetSemesterHandler
from app.modules.auth.api import GetLecturerProfileHandler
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
from app.modules.course_class.application.commands.attendance.create_attendance import (
    CreateAttendanceHandler,
)
from app.modules.course_class.application.commands.attendance.update_attendance import (
    UpdateAttendanceHandler,
)
from app.modules.course_class.application.commands.classes.create_course_class import (
    CreateCourseClassHandler,
)
from app.modules.course_class.application.commands.classes.create_teaching_assignment import (
    CreateTeachingAssignmentHandler,
)
from app.modules.course_class.application.commands.classes.delete_course_class import (
    DeleteCourseClassHandler,
)
from app.modules.course_class.application.commands.classes.delete_teaching_assignment import (
    DeleteTeachingAssignmentHandler,
)
from app.modules.course_class.application.commands.classes.update_course_class import (
    UpdateCourseClassHandler,
)
from app.modules.course_class.application.commands.classes.update_teaching_assignment import (
    UpdateTeachingAssignmentHandler,
)
from app.modules.course_class.application.commands.rooms.create_room import (
    CreateRoomHandler,
)
from app.modules.course_class.application.commands.rooms.delete_room import (
    DeleteRoomHandler,
)
from app.modules.course_class.application.commands.rooms.update_room import (
    UpdateRoomHandler,
)
from app.modules.course_class.application.commands.schedules.create_class_schedule import (
    CreateClassScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.create_class_session import (
    CreateClassSessionHandler,
)
from app.modules.course_class.application.commands.schedules.create_exam_schedule import (
    CreateExamScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.create_lesson_period import (
    CreateLessonPeriodHandler,
)
from app.modules.course_class.application.commands.schedules.delete_class_schedule import (
    DeleteClassScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.delete_class_session import (
    DeleteClassSessionHandler,
)
from app.modules.course_class.application.commands.schedules.delete_exam_schedule import (
    DeleteExamScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.delete_lesson_period import (
    DeleteLessonPeriodHandler,
)
from app.modules.course_class.application.commands.schedules.update_class_schedule import (
    UpdateClassScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.update_class_session import (
    UpdateClassSessionHandler,
)
from app.modules.course_class.application.commands.schedules.update_exam_schedule import (
    UpdateExamScheduleHandler,
)
from app.modules.course_class.application.commands.schedules.update_lesson_period import (
    UpdateLessonPeriodHandler,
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
from app.modules.course_class.application.queries.attendance.get_attendance import (
    GetAttendanceHandler,
)
from app.modules.course_class.application.queries.attendance.list_attendance_records import (
    ListAttendanceRecordsHandler,
)
from app.modules.course_class.application.queries.classes.get_course_class import (
    GetCourseClassHandler,
)
from app.modules.course_class.application.queries.classes.get_teaching_assignment import (
    GetTeachingAssignmentHandler,
)
from app.modules.course_class.application.queries.classes.list_course_classes import (
    ListCourseClassesHandler,
)
from app.modules.course_class.application.queries.classes.list_teaching_assignments import (
    ListTeachingAssignmentsHandler,
)
from app.modules.course_class.application.queries.rooms.get_room import GetRoomHandler
from app.modules.course_class.application.queries.rooms.list_rooms import (
    ListRoomsHandler,
)
from app.modules.course_class.application.queries.schedules.get_class_schedule import (
    GetClassScheduleHandler,
)
from app.modules.course_class.application.queries.schedules.get_class_session import (
    GetClassSessionHandler,
)
from app.modules.course_class.application.queries.schedules.get_exam_schedule import (
    GetExamScheduleHandler,
)
from app.modules.course_class.application.queries.schedules.get_lesson_period import (
    GetLessonPeriodHandler,
)
from app.modules.course_class.application.queries.schedules.list_class_schedules import (
    ListClassSchedulesHandler,
)
from app.modules.course_class.application.queries.schedules.list_class_sessions import (
    ListClassSessionsHandler,
)
from app.modules.course_class.application.queries.schedules.list_exam_schedules import (
    ListExamSchedulesHandler,
)
from app.modules.course_class.application.queries.schedules.list_lesson_periods import (
    ListLessonPeriodsHandler,
)
from app.modules.course_class.infrastructure.adapters.attendance_dependency_queries import (
    SqlModelAttendanceDependencies,
)
from app.modules.course_class.infrastructure.adapters.attendance_validation import (
    lecturer_teaches_session,
    validate_attendance,
)
from app.modules.course_class.infrastructure.adapters.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.course_class.infrastructure.adapters.reference_validation import (
    validate_course_class,
    validate_teaching_assignment,
)
from app.modules.course_class.infrastructure.adapters.room_validation import (
    validate_room_update,
)
from app.modules.course_class.infrastructure.adapters.schedule_dependency_queries import (
    SqlModelScheduleDependencies,
)
from app.modules.course_class.infrastructure.adapters.schedule_validation import (
    validate_class_schedule,
    validate_class_session,
    validate_exam_schedule,
    validate_lesson_period,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_attendance_repository import (
    SqlModelAttendanceRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_class_schedule_repository import (
    SqlModelClassScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_class_session_repository import (
    SqlModelClassSessionRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_exam_schedule_repository import (
    SqlModelExamScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_lesson_period_repository import (
    SqlModelLessonPeriodRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_room_repository import (
    SqlModelRoomRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)
from app.modules.enrollment.api import (
    GetEnrollmentHandler,
    SqlModelEnrollmentDependencies,
)
from app.modules.grading.api import (
    SqlModelGradingDependencies,
    remove_class_components,
    stage_default_components,
)


def build_room_commands(session: Session) -> RoomCommands:
    repository = SqlModelRoomRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return RoomCommands(
        create=CreateRoomHandler(repository),
        update=UpdateRoomHandler(
            repository, lambda values: validate_room_update(session, values)
        ),
        delete=DeleteRoomHandler(repository, schedule.has_room),
    )


def build_room_queries(session: Session) -> RoomQueries:
    repository = SqlModelRoomRepository(session)
    return RoomQueries(
        get=GetRoomHandler(repository),
        list_page=ListRoomsHandler(repository),
    )


def build_course_class_commands(
    session: Session,
    course_get: GetCourseHandler,
    semester_get: GetSemesterHandler,
    lecturer_get: GetLecturerProfileHandler,
) -> CourseClassCommands:
    repository = SqlModelCourseClassRepository(
        session,
        stage_defaults=stage_default_components,
        remove_components=remove_class_components,
        validate_schedule=validate_class_schedule,
    )
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return CourseClassCommands(
        create=CreateCourseClassHandler(
            repository,
            lambda values: validate_course_class(
                session, values, course_get, semester_get, lecturer_get
            ),
        ),
        update=UpdateCourseClassHandler(
            repository,
            lambda values: validate_course_class(
                session, values, course_get, semester_get, lecturer_get
            ),
        ),
        delete=DeleteCourseClassHandler(
            repository,
            lambda id: (
                classes.has_teaching_assignments(id)
                or schedule.has_course_class(id)
                or enrollments.has_course_class(id)
            ),
        ),
    )


def build_course_class_queries(session: Session) -> CourseClassQueries:
    repository = SqlModelCourseClassRepository(
        session,
        stage_defaults=stage_default_components,
        remove_components=remove_class_components,
        validate_schedule=validate_class_schedule,
    )
    return CourseClassQueries(
        get=GetCourseClassHandler(repository),
        list_page=ListCourseClassesHandler(repository),
    )


def build_teaching_assignment_commands(
    session: Session, lecturer_get: GetLecturerProfileHandler
) -> TeachingAssignmentCommands:
    repository = SqlModelTeachingAssignmentRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    grading = SqlModelGradingDependencies(session)
    return TeachingAssignmentCommands(
        create=CreateTeachingAssignmentHandler(
            repository,
            lambda values: validate_teaching_assignment(session, values, lecturer_get),
        ),
        update=UpdateTeachingAssignmentHandler(
            repository,
            lambda values: validate_teaching_assignment(session, values, lecturer_get),
        ),
        delete=DeleteTeachingAssignmentHandler(
            repository,
            lambda course_class_id, lecturer_id: (
                classes.is_finalized(course_class_id)
                or schedule.has_course_class_lecturer_session(
                    course_class_id, lecturer_id
                )
                or grading.has_lecturer_grades_for_enrollments(
                    lecturer_id, enrollments.ids_for_class(course_class_id)
                )
            ),
        ),
    )


def build_teaching_assignment_queries(session: Session) -> TeachingAssignmentQueries:
    repository = SqlModelTeachingAssignmentRepository(session)
    return TeachingAssignmentQueries(
        get=GetTeachingAssignmentHandler(repository),
        list_page=ListTeachingAssignmentsHandler(repository),
    )


def build_lesson_period_commands(session: Session) -> LessonPeriodCommands:
    repository = SqlModelLessonPeriodRepository(session)
    return LessonPeriodCommands(
        create=CreateLessonPeriodHandler(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        update=UpdateLessonPeriodHandler(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        delete=DeleteLessonPeriodHandler(repository),
    )


def build_lesson_period_queries(session: Session) -> LessonPeriodQueries:
    repository = SqlModelLessonPeriodRepository(session)
    return LessonPeriodQueries(
        get=GetLessonPeriodHandler(repository),
        list_page=ListLessonPeriodsHandler(repository),
    )


def build_class_schedule_commands(session: Session) -> ClassScheduleCommands:
    repository = SqlModelClassScheduleRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return ClassScheduleCommands(
        create=CreateClassScheduleHandler(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        update=UpdateClassScheduleHandler(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        delete=DeleteClassScheduleHandler(repository, schedule.has_class_schedule),
    )


def build_class_schedule_queries(session: Session) -> ClassScheduleQueries:
    repository = SqlModelClassScheduleRepository(session)
    return ClassScheduleQueries(
        get=GetClassScheduleHandler(repository),
        list_page=ListClassSchedulesHandler(repository),
    )


def build_class_session_commands(
    session: Session, lecturer_get: GetLecturerProfileHandler
) -> ClassSessionCommands:
    repository = SqlModelClassSessionRepository(session)
    attendance = SqlModelAttendanceDependencies(session)
    return ClassSessionCommands(
        create=CreateClassSessionHandler(
            repository,
            lambda values: validate_class_session(session, values, lecturer_get),
        ),
        update=UpdateClassSessionHandler(
            repository,
            lambda values: validate_class_session(session, values, lecturer_get),
        ),
        delete=DeleteClassSessionHandler(repository, attendance.has_session),
    )


def build_class_session_queries(session: Session) -> ClassSessionQueries:
    repository = SqlModelClassSessionRepository(session)
    return ClassSessionQueries(
        get=GetClassSessionHandler(repository),
        list_page=ListClassSessionsHandler(repository),
    )


def build_exam_schedule_commands(session: Session) -> ExamScheduleCommands:
    repository = SqlModelExamScheduleRepository(session)
    return ExamScheduleCommands(
        create=CreateExamScheduleHandler(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        update=UpdateExamScheduleHandler(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        delete=DeleteExamScheduleHandler(repository),
    )


def build_exam_schedule_queries(session: Session) -> ExamScheduleQueries:
    repository = SqlModelExamScheduleRepository(session)
    return ExamScheduleQueries(
        get=GetExamScheduleHandler(repository),
        list_page=ListExamSchedulesHandler(repository),
    )


def build_attendance_commands(
    session: Session,
    enrollment_get: GetEnrollmentHandler,
    lecturer_get: GetLecturerProfileHandler,
) -> AttendanceCommands:
    repository = SqlModelAttendanceRepository(session)
    can_mark = lambda class_session_id, lecturer_id: lecturer_teaches_session(
        session, class_session_id, lecturer_id
    )
    return AttendanceCommands(
        create=CreateAttendanceHandler(
            repository,
            lambda values: validate_attendance(
                session, values, enrollment_get, lecturer_get
            ),
            can_mark,
        ),
        update=UpdateAttendanceHandler(
            repository,
            can_mark,
            lambda values: validate_attendance(
                session, values, enrollment_get, lecturer_get
            ),
        ),
    )


def build_attendance_queries(session: Session) -> AttendanceQueries:
    repository = SqlModelAttendanceRepository(session)
    can_mark = lambda class_session_id, lecturer_id: lecturer_teaches_session(
        session, class_session_id, lecturer_id
    )
    return AttendanceQueries(
        get=GetAttendanceHandler(repository, can_mark),
        list_page=ListAttendanceRecordsHandler(repository),
    )
