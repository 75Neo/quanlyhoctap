"""Composition of course_class use cases."""

from sqlmodel import Session

from app.modules.academic.application.use_cases.calendar_get_semester import (
    GetSemesterUseCase,
)
from app.modules.academic.application.use_cases.courses_get_course import (
    GetCourseUseCase,
)
from app.modules.auth.application.use_cases.get_lecturer_profile import (
    GetLecturerProfileUseCase,
)
from app.modules.course_class.application.contracts.operations import (
    AttendanceOperations,
    ClassScheduleOperations,
    ClassSessionOperations,
    CourseClassOperations,
    ExamScheduleOperations,
    LessonPeriodOperations,
    RoomOperations,
    TeachingAssignmentOperations,
)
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
from app.modules.enrollment.application.use_cases.enrollments_get_enrollment import (
    GetEnrollmentUseCase,
)
from app.modules.enrollment.infrastructure.adapters.dependency_queries import (
    SqlModelEnrollmentDependencies,
)
from app.modules.grading.infrastructure.adapters.default_components import (
    remove_class_components,
    stage_default_components,
)
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)


def build_room_use_cases(session: Session) -> RoomOperations:
    repository = SqlModelRoomRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return RoomOperations(
        create=CreateRoomUseCase(repository),
        get=GetRoomUseCase(repository),
        list_page=ListRoomsUseCase(repository),
        update=UpdateRoomUseCase(
            repository, lambda values: validate_room_update(session, values)
        ),
        delete=DeleteRoomUseCase(repository, schedule.has_room),
    )


def build_course_class_use_cases(
    session: Session,
    course_get: GetCourseUseCase,
    semester_get: GetSemesterUseCase,
    lecturer_get: GetLecturerProfileUseCase,
) -> CourseClassOperations:
    repository = SqlModelCourseClassRepository(
        session,
        stage_defaults=stage_default_components,
        remove_components=remove_class_components,
        validate_schedule=validate_class_schedule,
    )
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return CourseClassOperations(
        create=CreateCourseClassUseCase(
            repository,
            lambda values: validate_course_class(
                session, values, course_get, semester_get, lecturer_get
            ),
        ),
        get=GetCourseClassUseCase(repository),
        list_page=ListCourseClassesUseCase(repository),
        update=UpdateCourseClassUseCase(
            repository,
            lambda values: validate_course_class(
                session, values, course_get, semester_get, lecturer_get
            ),
        ),
        delete=DeleteCourseClassUseCase(
            repository,
            lambda id: (
                classes.has_teaching_assignments(id)
                or schedule.has_course_class(id)
                or enrollments.has_course_class(id)
            ),
        ),
    )


def build_teaching_assignment_use_cases(
    session: Session, lecturer_get: GetLecturerProfileUseCase
) -> TeachingAssignmentOperations:
    repository = SqlModelTeachingAssignmentRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    grading = SqlModelGradingDependencies(session)
    return TeachingAssignmentOperations(
        create=CreateTeachingAssignmentUseCase(
            repository,
            lambda values: validate_teaching_assignment(session, values, lecturer_get),
        ),
        get=GetTeachingAssignmentUseCase(repository),
        list_page=ListTeachingAssignmentsUseCase(repository),
        update=UpdateTeachingAssignmentUseCase(
            repository,
            lambda values: validate_teaching_assignment(session, values, lecturer_get),
        ),
        delete=DeleteTeachingAssignmentUseCase(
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


def build_lesson_period_use_cases(session: Session) -> LessonPeriodOperations:
    repository = SqlModelLessonPeriodRepository(session)
    return LessonPeriodOperations(
        create=CreateLessonPeriodUseCase(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        get=GetLessonPeriodUseCase(repository),
        list_page=ListLessonPeriodsUseCase(repository),
        update=UpdateLessonPeriodUseCase(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        delete=DeleteLessonPeriodUseCase(repository),
    )


def build_class_schedule_use_cases(session: Session) -> ClassScheduleOperations:
    repository = SqlModelClassScheduleRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return ClassScheduleOperations(
        create=CreateClassScheduleUseCase(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        get=GetClassScheduleUseCase(repository),
        list_page=ListClassSchedulesUseCase(repository),
        update=UpdateClassScheduleUseCase(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        delete=DeleteClassScheduleUseCase(repository, schedule.has_class_schedule),
    )


def build_class_session_use_cases(
    session: Session, lecturer_get: GetLecturerProfileUseCase
) -> ClassSessionOperations:
    repository = SqlModelClassSessionRepository(session)
    attendance = SqlModelAttendanceDependencies(session)
    return ClassSessionOperations(
        create=CreateClassSessionUseCase(
            repository,
            lambda values: validate_class_session(session, values, lecturer_get),
        ),
        get=GetClassSessionUseCase(repository),
        list_page=ListClassSessionsUseCase(repository),
        update=UpdateClassSessionUseCase(
            repository,
            lambda values: validate_class_session(session, values, lecturer_get),
        ),
        delete=DeleteClassSessionUseCase(repository, attendance.has_session),
    )


def build_exam_schedule_use_cases(session: Session) -> ExamScheduleOperations:
    repository = SqlModelExamScheduleRepository(session)
    return ExamScheduleOperations(
        create=CreateExamScheduleUseCase(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        get=GetExamScheduleUseCase(repository),
        list_page=ListExamSchedulesUseCase(repository),
        update=UpdateExamScheduleUseCase(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        delete=DeleteExamScheduleUseCase(repository),
    )


def build_attendance_use_cases(
    session: Session,
    enrollment_get: GetEnrollmentUseCase,
    lecturer_get: GetLecturerProfileUseCase,
) -> AttendanceOperations:
    repository = SqlModelAttendanceRepository(session)
    can_mark = lambda class_session_id, lecturer_id: lecturer_teaches_session(
        session, class_session_id, lecturer_id
    )
    return AttendanceOperations(
        create=CreateAttendanceUseCase(
            repository,
            lambda values: validate_attendance(
                session, values, enrollment_get, lecturer_get
            ),
            can_mark,
        ),
        get=GetAttendanceUseCase(repository, can_mark),
        list_page=ListAttendanceRecordsUseCase(repository),
        update=UpdateAttendanceUseCase(
            repository,
            can_mark,
            lambda values: validate_attendance(
                session, values, enrollment_get, lecturer_get
            ),
        ),
    )
