"""Seed demo data into the learning management system database.

Run from backend/: uv run --package backend python -m scripts.seed_data

Deletes all seed-relevant tables then inserts a consistent demo dataset for
local development. Intended to run on the developer's machine only. All
accounts share the password "Vovanduy@123".

No existing application code is modified; only rows are inserted into tables
that already exist via migrations.
"""

import sys
from datetime import UTC, date, datetime, time
from decimal import Decimal
from typing import TypedDict
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Session

from app.core.config import app_config
from app.core.database import create_database_engine
from app.modules.academic.domain.entities import (
    AcademicYear,
    Course,
    Curriculum,
    Semester,
)
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    CourseStatus,
    CurriculumStatus,
    SemesterStatus,
)
from app.modules.academic.infrastructure.persistence.models import (
    SqlModelCoursePrerequisite,
    SqlModelCurriculumCourse,
)
from app.modules.academic.infrastructure.persistence.repositories import (
    SqlModelAcademicYearRepository,
    SqlModelCourseRepository,
    SqlModelCurriculumRepository,
    SqlModelSemesterRepository,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.entities.lecturer import Lecturer
from app.modules.auth.domain.entities.student import Student
from app.modules.auth.domain.types import (
    LecturerStatus,
    Role,
    StudentStatus,
    UserStatus,
)
from app.modules.auth.infrastructure.adapters.security_password import hash_password
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelLecturerRepository,
    SqlModelStudentRepository,
    SqlModelUserRepository,
)
from app.modules.course_class.domain.entities import (
    ClassSchedule,
    ClassSession,
    CourseClass,
    ExamSchedule,
    Room,
)
from app.modules.course_class.domain.types import (
    ClassSessionStatus,
    CourseClassStatus,
    ExamScheduleStatus,
    ExamType,
    GradingStatus,
    RoomStatus,
)
from app.modules.course_class.infrastructure.persistence.models import (
    SqlModelLessonPeriod,
    SqlModelTeachingAssignment,
)
from app.modules.course_class.infrastructure.persistence.repositories import (
    SqlModelClassScheduleRepository,
    SqlModelClassSessionRepository,
    SqlModelCourseClassRepository,
    SqlModelExamScheduleRepository,
    SqlModelRoomRepository,
)
from app.modules.enrollment.domain.entities import Enrollment, RegistrationPeriod
from app.modules.enrollment.domain.types import (
    EnrollmentStatus,
    RegistrationPeriodStatus,
)
from app.modules.enrollment.infrastructure.persistence.repositories import (
    SqlModelEnrollmentRepository,
    SqlModelRegistrationPeriodRepository,
)
from app.modules.grading.domain.entities import Grade, GradeComponent
from app.modules.grading.infrastructure.persistence.repositories import (
    SqlModelGradeComponentRepository,
    SqlModelGradeRepository,
)
from app.modules.notification.domain.models import NotificationType
from app.modules.notification.infrastructure.persistence.repository import (
    SqlModelNotificationRepository,
)

PASSWORD = "Vovanduy@123"
NOW = datetime.now(UTC)


class AuthIds(TypedDict):
    admin_id: str
    aa_id: str
    lecturer_ids: dict[str, str]
    student_ids: dict[str, str]


class AcademicIds(TypedDict):
    academic_year_id: str
    semester_1_id: str
    semester_2_id: str
    curriculum_id: str
    course_ids: dict[str, str]


class CcIds(TypedDict):
    room_ids: dict[str, str]
    course_class_ids: dict[str, str]
    schedule_ids: dict[str, str]
    session_ids: dict[str, str]


class EnrollmentIds(TypedDict):
    enrollment_ids: dict[str, str]
    registration_period_id: str


def hash_pw(password: str) -> str:
    result = hash_password(password)
    hashed = result.value_or(None)
    if hashed is None:
        print("Could not hash password.", file=sys.stderr)
        sys.exit(1)
    return hashed


def delete_all(session: Session) -> None:
    """Delete all seed-relevant tables in FK-safe order."""
    tables = [
        "attendance",
        "grade",
        "grade_component",
        "enrollment",
        "class_session",
        "class_schedule",
        "exam_schedule",
        "teaching_assignment",
        "course_class",
        "room",
        "lesson_period",
        "curriculum_course",
        "course_prerequisite",
        "curriculum",
        "course",
        "semester",
        "academic_year",
        "registration_period",
        "student",
        "lecturer",
        "user",
        "notification_recipient",
        "notification",
    ]
    for table in tables:
        session.connection().execute(sa.text(f'DELETE FROM "{table}"'))
    session.commit()


def seed_auth(
    session: Session, curriculum_id: str
) -> AuthIds:
    """Create users, student and lecturer profiles. Returns ID maps."""
    user_repo = SqlModelUserRepository(session)
    student_repo = SqlModelStudentRepository(session)
    lecturer_repo = SqlModelLecturerRepository(session)

    password_hash = hash_pw(PASSWORD)

    def add_user(role: Role, email: str, full_name: str) -> str:
        uid = str(uuid4())
        user_repo.add_user(User(
            id=uid, role=role, email=email, password_hash=password_hash,
            full_name=full_name, status=UserStatus.ACTIVE,
            created_at=NOW, updated_at=NOW,
        ))
        return uid

    # Admin
    admin_id = add_user(Role.ADMIN, "admin@hocvien.edu.vn", "Nguyễn Văn Admin")

    # Academic affairs
    aa_id = add_user(
        Role.ACADEMIC_AFFAIRS, "aa@hocvien.edu.vn", "Trần Văn Phòng Đào Tạo"
    )

    # Lecturers
    lecturer_ids: dict[str, str] = {}
    for key, email, full_name, code in [
        ("gv001", "gv001@hocvien.edu.vn", "Ths. Nguyễn Thị Lan", "GV001"),
        ("gv002", "gv002@hocvien.edu.vn", "Ths. Trần Hoàng Nam", "GV002"),
        ("gv003", "gv003@hocvien.edu.vn", "Ths. Lê Minh Đức", "GV003"),
    ]:
        uid = add_user(Role.LECTURER, email, full_name)
        lecturer_repo.add_lecturer(Lecturer(
            user_id=uid, lecturer_code=code,
            academic_title="Ths.", lecturer_status=LecturerStatus.ACTIVE,
        ))
        lecturer_ids[key] = uid

    # Students (linked to curriculum)
    student_ids: dict[str, str] = {}
    for key, email, full_name, code in [
        ("sv001", "sv001@hocvien.edu.vn", "Nguyễn Thị Mai", "SV001"),
        ("sv002", "sv002@hocvien.edu.vn", "Trần Văn Nam", "SV002"),
        ("sv003", "sv003@hocvien.edu.vn", "Lê Thị Hoa", "SV003"),
        ("sv004", "sv004@hocvien.edu.vn", "Phạm Văn Đức", "SV004"),
        ("sv005", "sv005@hocvien.edu.vn", "Hoàng Thị Lan", "SV005"),
        ("sv006", "sv006@hocvien.edu.vn", "Võ Văn Sơn", "SV006"),
        ("sv007", "sv007@hocvien.edu.vn", "Đỗ Thị Hằng", "SV007"),
        ("sv008", "sv008@hocvien.edu.vn", "Bùi Văn Quang", "SV008"),
    ]:
        uid = add_user(Role.STUDENT, email, full_name)
        student_repo.add_student(Student(
            user_id=uid, curriculum_id=curriculum_id, student_code=code,
            enrollment_date=date(2024, 9, 1), student_status=StudentStatus.ACTIVE,
        ))
        student_ids[key] = uid

    return AuthIds(
        admin_id=admin_id,
        aa_id=aa_id,
        lecturer_ids=lecturer_ids,
        student_ids=student_ids,
    )


def seed_academic(session: Session) -> AcademicIds:
    """Create academic year, semesters, courses, curriculum. Returns ID maps."""
    ay_repo = SqlModelAcademicYearRepository(session)
    sem_repo = SqlModelSemesterRepository(session)
    course_repo = SqlModelCourseRepository(session)
    curr_repo = SqlModelCurriculumRepository(session)

    # Academic year
    ay_id = str(uuid4())
    ay_repo.add(AcademicYear(
        id=ay_id, code="2024-2025", start_year=2024, end_year=2025,
        start_date=date(2024, 8, 1), end_date=date(2025, 7, 31),
        status=AcademicYearStatus.ACTIVE,
    ))

    # Semesters
    sem1_id = str(uuid4())
    sem_repo.add(Semester(
        id=sem1_id, academic_year_id=ay_id, semester_no=1,
        name="Học kỳ I 2024-2025", start_date=date(2024, 8, 1),
        end_date=date(2024, 12, 31), status=SemesterStatus.ACTIVE,
    ))

    sem2_id = str(uuid4())
    sem_repo.add(Semester(
        id=sem2_id, academic_year_id=ay_id, semester_no=2,
        name="Học kỳ II 2024-2025", start_date=date(2025, 1, 1),
        end_date=date(2025, 5, 31), status=SemesterStatus.ACTIVE,
    ))

    # Courses
    course_data = [
        ("mat101", "MAT101", "Toán cao cấp", 3, "Toán rời rạc và giải tích"),
        ("pro101", "PRO101", "Lập trình Python", 3, "Nhập môn lập trình Python"),
        ("dbs101", "DBS101", "Cơ sở dữ liệu", 3, "Thiết kế và truy vấn CSDL"),
        ("net101", "NET101", "Mạng máy tính", 3, "Cơ sở mạng máy tính"),
        ("os101", "OS101", "Hệ điều hành", 3, "Nguyên lý hệ điều hành"),
        ("swa101", "SWA101", "Kiến trúc phần mềm", 3, "Thiết kế kiến trúc phần mềm"),
    ]
    course_ids: dict[str, str] = {}
    for key, code, name, credits, desc in course_data:
        cid = str(uuid4())
        course_repo.add(Course(
            id=cid, code=code, name=name, credits=credits,
            description=desc, status=CourseStatus.ACTIVE,
            created_at=NOW, updated_at=NOW,
        ))
        course_ids[key] = cid

    # Curriculum (DRAFT first so we can attach courses)
    curr_id = str(uuid4())
    curr_repo.add(Curriculum(
        id=curr_id, code="CNTT2024", name="Công nghệ thông tin",
        version_no=1, total_credits=120, status=CurriculumStatus.DRAFT,
        created_at=NOW, updated_at=NOW,
    ))

    # Curriculum courses (direct model insert to avoid version-update logic)
    for course_key, rec_sem, is_required, group in [
        ("mat101", 1, True, "Bắt buộc"),
        ("pro101", 1, True, "Bắt buộc"),
        ("dbs101", 2, True, "Bắt buộc"),
        ("net101", 2, True, "Bắt buộc"),
        ("os101", 3, True, "Bắt buộc"),
        ("swa101", 3, True, "Bắt buộc"),
    ]:
        session.add(SqlModelCurriculumCourse(
            curriculum_id=UUID(curr_id),
            course_id=UUID(course_ids[course_key]),
            recommended_semester=rec_sem,
            is_required=is_required,
            course_group=group,
        ))
    session.commit()

    # Course prerequisites
    for course_key, prereq_key, min_grade in [
        ("pro101", "mat101", "D"),
        ("dbs101", "pro101", "D"),
    ]:
        session.add(SqlModelCoursePrerequisite(
            course_id=UUID(course_ids[course_key]),
            prerequisite_course_id=UUID(course_ids[prereq_key]),
            minimum_grade=min_grade,
        ))
    session.commit()

    # Activate curriculum (version_no 1 -> 2)
    existing = curr_repo.get_by_id(curr_id)
    if existing is None:
        raise RuntimeError("Curriculum not found after insert")
    revised = Curriculum(
        id=existing.id, code=existing.code, name=existing.name,
        version_no=existing.version_no + 1, total_credits=existing.total_credits,
        status=CurriculumStatus.ACTIVE, created_at=existing.created_at,
        updated_at=NOW,
    )
    curr_repo.update(revised)

    return AcademicIds(
        academic_year_id=ay_id,
        semester_1_id=sem1_id,
        semester_2_id=sem2_id,
        curriculum_id=curr_id,
        course_ids=course_ids,
    )


def seed_course_class_full(
    session: Session,
    academic_ids: AcademicIds,
    lecturer_ids: dict[str, str],
) -> CcIds:
    """Create rooms, lesson periods, course classes, schedules, sessions, exams."""
    room_repo = SqlModelRoomRepository(session)
    cc_repo = SqlModelCourseClassRepository(session)
    cs_repo = SqlModelClassScheduleRepository(session)
    css_repo = SqlModelClassSessionRepository(session)
    es_repo = SqlModelExamScheduleRepository(session)

    course_ids = academic_ids["course_ids"]
    semester_1_id = academic_ids["semester_1_id"]
    semester_2_id = academic_ids["semester_2_id"]

    # Rooms
    room_ids: dict[str, str] = {}
    for key, code, building, capacity in [
        ("r101", "A101", "Tòa A", 50),
        ("r201", "B201", "Tòa B", 40),
        ("r301", "C301", "Tòa C", 30),
        ("rmay", "MÁY", "Tòa D", 30),
    ]:
        rid = str(uuid4())
        room_repo.add(Room(
            id=rid, code=code, building=building, capacity=capacity,
            status=RoomStatus.AVAILABLE,
        ))
        room_ids[key] = rid

    # Lesson periods (period_no is the primary key)
    for period_no, name, start_t, end_t in [
        (1, "Tiết 1", time(7, 30), time(9, 0)),
        (2, "Tiết 2", time(9, 15), time(10, 45)),
        (3, "Tiết 3", time(11, 0), time(12, 30)),
        (4, "Tiết 4", time(13, 15), time(14, 45)),
        (5, "Tiết 5", time(15, 0), time(16, 30)),
    ]:
        session.add(SqlModelLessonPeriod(
            period_no=period_no, name=name,
            start_time=start_t, end_time=end_t,
        ))
    session.commit()

    # Course classes
    cc_ids: dict[str, str] = {}
    for key, course_key, sem_id, class_code, capacity in [
        ("cc_pro101_hk1", "pro101", semester_1_id, "PRO101.HK1", 40),
        ("cc_dbs101_hk1", "dbs101", semester_1_id, "DBS101.HK1", 40),
        ("cc_net101_hk1", "net101", semester_1_id, "NET101.HK1", 40),
        ("cc_mat101_hk2", "mat101", semester_2_id, "MAT101.HK2", 50),
        ("cc_os101_hk2", "os101", semester_2_id, "OS101.HK2", 40),
    ]:
        cid = str(uuid4())
        cc_repo.add(CourseClass(
            id=cid, course_id=course_ids[course_key],
            semester_id=sem_id,
            class_code=class_code, capacity=capacity,
            status=CourseClassStatus.OPEN, grading_status=GradingStatus.DRAFT,
            finalized_by=None, finalized_at=None,
            created_at=NOW, updated_at=NOW,
        ))
        cc_ids[key] = cid

    # Teaching assignments (direct model insert, composite PK with FK)
    for cc_key, lecturer_key in [
        ("cc_pro101_hk1", "gv001"),
        ("cc_dbs101_hk1", "gv002"),
        ("cc_net101_hk1", "gv003"),
        ("cc_mat101_hk2", "gv001"),
        ("cc_os101_hk2", "gv002"),
    ]:
        session.add(SqlModelTeachingAssignment(
            course_class_id=UUID(cc_ids[cc_key]),
            lecturer_id=UUID(lecturer_ids[lecturer_key]),
            assigned_at=NOW,
        ))
    session.commit()

    # Class schedules (day_of_week: 2=Monday, 4=Wednesday, etc.)
    schedule_ids: dict[str, str] = {}
    for key, cc_key, room_key, day, start_p, end_p, start_d, end_d in [
        ("sch_pro101_mon", "cc_pro101_hk1", "r101", 2, 1, 2,
         date(2024, 8, 5), date(2024, 12, 16)),
        ("sch_dbs101_wed", "cc_dbs101_hk1", "r201", 4, 3, 4,
         date(2024, 8, 7), date(2024, 12, 18)),
        ("sch_net101_fri", "cc_net101_hk1", "r301", 6, 1, 2,
         date(2024, 8, 9), date(2024, 12, 20)),
        ("sch_mat101_tue", "cc_mat101_hk2", "r101", 3, 4, 5,
         date(2025, 1, 7), date(2025, 5, 13)),
        ("sch_os101_thu", "cc_os101_hk2", "r201", 5, 2, 3,
         date(2025, 1, 9), date(2025, 5, 15)),
    ]:
        sid = str(uuid4())
        cs_repo.add(ClassSchedule(
            id=sid, course_class_id=cc_ids[cc_key],
            room_id=room_ids[room_key], day_of_week=day,
            start_period_no=start_p, end_period_no=end_p,
            start_date=start_d, end_date=end_d,
        ))
        schedule_ids[key] = sid

    # Class sessions
    session_ids: dict[str, str] = {}
    for key, cc_key, sch_key, lecturer_key, room_key, start_p, end_p, sess_date, topic, status in [
        ("sess_pro101_1", "cc_pro101_hk1", "sch_pro101_mon", "gv001", "r101", 1, 2,
         date(2024, 8, 5), "Giới thiệu môn Lập trình Python",
         ClassSessionStatus.COMPLETED),
        ("sess_pro101_2", "cc_pro101_hk1", "sch_pro101_mon", "gv001", "r101", 1, 2,
         date(2024, 8, 12), "Biến số và kiểu dữ liệu",
         ClassSessionStatus.COMPLETED),
        ("sess_dbs101_1", "cc_dbs101_hk1", "sch_dbs101_wed", "gv002", "r201", 3, 4,
         date(2024, 8, 7), "Giới thiệu Cơ sở dữ liệu",
         ClassSessionStatus.COMPLETED),
        ("sess_net101_1", "cc_net101_hk1", "sch_net101_fri", "gv003", "r301", 1, 2,
         date(2024, 8, 9), "Giới thiệu Mạng máy tính",
         ClassSessionStatus.SCHEDULED),
        ("sess_mat101_1", "cc_mat101_hk2", "sch_mat101_tue", "gv001", "r101", 4, 5,
         date(2025, 1, 7), "Giới thiệu Toán cao cấp",
         ClassSessionStatus.SCHEDULED),
    ]:
        sid = str(uuid4())
        css_repo.add(ClassSession(
            id=sid, course_class_id=cc_ids[cc_key],
            class_schedule_id=schedule_ids[sch_key],
            lecturer_id=lecturer_ids[lecturer_key],
            room_id=room_ids[room_key],
            start_period_no=start_p, end_period_no=end_p,
            session_date=sess_date, topic=topic, status=status,
        ))
        session_ids[key] = sid

    # Exam schedules
    for key, cc_key, room_key, start_p, end_p, ex_type, ex_date, status in [
        ("exam_pro101_mid", "cc_pro101_hk1", "r101", 1, 2, ExamType.MIDTERM,
         date(2024, 10, 14), ExamScheduleStatus.SCHEDULED),
        ("exam_pro101_final", "cc_pro101_hk1", "r101", 1, 3, ExamType.FINAL,
         date(2024, 12, 16), ExamScheduleStatus.SCHEDULED),
        ("exam_dbs101_mid", "cc_dbs101_hk1", "r201", 3, 4, ExamType.MIDTERM,
         date(2024, 10, 16), ExamScheduleStatus.SCHEDULED),
    ]:
        sid = str(uuid4())
        es_repo.add(ExamSchedule(
            id=sid, course_class_id=cc_ids[cc_key],
            room_id=room_ids[room_key],
            start_period_no=start_p, end_period_no=end_p,
            type=ex_type, exam_date=ex_date, status=status,
        ))

    return CcIds(
        room_ids=room_ids,
        course_class_ids=cc_ids,
        schedule_ids=schedule_ids,
        session_ids=session_ids,
    )


def seed_enrollment(
    session: Session,
    academic_ids: AcademicIds,
    course_class_ids: dict[str, str],
    student_ids: dict[str, str],
) -> EnrollmentIds:
    """Create registration periods and enrollments. Returns enrollment ID map."""
    rp_repo = SqlModelRegistrationPeriodRepository(session)
    en_repo = SqlModelEnrollmentRepository(session)

    semester_1_id = academic_ids["semester_1_id"]

    # Registration period
    rp_id = str(uuid4())
    rp_repo.add(RegistrationPeriod(
        id=rp_id, semester_id=semester_1_id,
        name="Đăng ký học kỳ I 2024-2025",
        start_at=datetime(2024, 7, 1, 8, 0, 0, tzinfo=UTC),
        end_at=datetime(2024, 7, 15, 17, 0, 0, tzinfo=UTC),
        cancel_until=datetime(2024, 7, 20, 17, 0, 0, tzinfo=UTC),
        max_credits=25, status=RegistrationPeriodStatus.CLOSED,
    ))

    # Enrollments: each student registers for 2-3 classes in semester 1
    enrollment_ids: dict[str, str] = {}
    for sv_key, cc_keys in [
        ("sv001", ["cc_pro101_hk1", "cc_dbs101_hk1"]),
        ("sv002", ["cc_pro101_hk1", "cc_net101_hk1"]),
        ("sv003", ["cc_dbs101_hk1", "cc_net101_hk1"]),
        ("sv004", ["cc_pro101_hk1"]),
        ("sv005", ["cc_pro101_hk1", "cc_dbs101_hk1", "cc_net101_hk1"]),
        ("sv006", ["cc_dbs101_hk1"]),
        ("sv007", ["cc_net101_hk1"]),
        ("sv008", ["cc_pro101_hk1", "cc_dbs101_hk1"]),
    ]:
        for cc_key in cc_keys:
            eid = str(uuid4())
            en_repo.add(Enrollment(
                id=eid, student_id=student_ids[sv_key],
                course_class_id=course_class_ids[cc_key],
                registration_period_id=rp_id,
                status=EnrollmentStatus.REGISTERED,
                registered_at=NOW, cancelled_at=None,
                final_score=None, letter_grade=None, result=None,
            ))
            enrollment_ids[f"{sv_key}:{cc_key}"] = eid

    return EnrollmentIds(
        enrollment_ids=enrollment_ids,
        registration_period_id=rp_id,
    )


def seed_grading(
    session: Session,
    course_class_ids: dict[str, str],
    enrollment_ids_map: dict[str, str],
    updated_by: str,
) -> None:
    """Create grade components and grades."""
    gc_repo = SqlModelGradeComponentRepository(session)
    g_repo = SqlModelGradeRepository(session)

    # Grade components for PRO101.HK1
    cc_pro101 = course_class_ids["cc_pro101_hk1"]
    components = [
        ("gc_pro101_att", cc_pro101, "Điểm chuyên cần", Decimal(10), Decimal(10), 1),
        ("gc_pro101_test1", cc_pro101, "Bài kiểm tra 1", Decimal(15), Decimal(10), 2),
        ("gc_pro101_test2", cc_pro101, "Bài kiểm tra 2", Decimal(15), Decimal(10), 3),
        ("gc_pro101_final", cc_pro101, "Điểm thi", Decimal(60), Decimal(10), 4),
    ]
    gc_ids: dict[str, str] = {}
    for key, cc_id, name, weight, max_score, order in components:
        gid = str(uuid4())
        gc_repo.add(GradeComponent(
            id=gid, course_class_id=cc_id, name=name, weight=weight,
            max_score=max_score, display_order=order,
        ))
        gc_ids[key] = gid

    # Grades for each enrollment in PRO101.HK1
    for key, eid in enrollment_ids_map.items():
        _, cc_key = key.rsplit(":", 1)
        if cc_key != "cc_pro101_hk1":
            continue
        for comp_key, comp_id in gc_ids.items():
            score = Decimal("8.5") if comp_key == "gc_pro101_final" else Decimal("9.0")
            g_repo.add(Grade(
                enrollment_id=eid, grade_component_id=comp_id,
                score=score, updated_by=updated_by, updated_at=NOW,
            ))


def seed_notification(
    session: Session,
    auth_ids: AuthIds,
    course_class_ids: dict[str, str],
) -> None:
    """Create notifications and inbox items."""
    notif_repo = SqlModelNotificationRepository(session)

    sender_id = auth_ids["admin_id"]
    cc_pro101 = course_class_ids["cc_pro101_hk1"]

    # General notification to all students
    n1 = notif_repo.create(
        sender_id=sender_id, type=NotificationType.GENERAL,
        title="Chào mừng năm học 2024-2025",
        content="Chào mừng mọi người đến với năm học mới. "
        "Hãy đăng ký học kịp hạn.",
        course_class_id=None,
    )
    notif_repo.publish(
        id=n1.id, sender_id=sender_id,
        recipients=list(auth_ids["student_ids"].values()),
    )

    # Class-specific notification
    n2 = notif_repo.create(
        sender_id=auth_ids["lecturer_ids"]["gv001"],
        type=NotificationType.CLASS,
        title="Lịch trình giảng dạy Lập trình Python",
        content="Môn Lập trình Python bắt đầu từ ngày 05/08/2024, "
        "thứ Hai tiết 1-2 tại phòng A101.",
        course_class_id=cc_pro101,
    )
    recipient_ids = list(auth_ids["student_ids"].values())
    notif_repo.publish(
        id=n2.id, sender_id=auth_ids["lecturer_ids"]["gv001"],
        recipients=recipient_ids,
    )


def main() -> int:
    engine = create_database_engine(str(app_config.database_url))
    try:
        with Session(engine) as session:
            print("Đang xóa dữ liệu cũ...")
            delete_all(session)

            print("Đang seed academic (năm học, môn học, chương trình)...")
            academic_ids = seed_academic(session)

            print("Đang seed auth (tài khoản & profile)...")
            auth_ids = seed_auth(session, academic_ids["curriculum_id"])

            print("Đang seed course_class (phòng, tiết, lớp, lịch, buổi học)...")
            cc_ids = seed_course_class_full(
                session,
                academic_ids,
                auth_ids["lecturer_ids"],
            )

            print("Đang seed enrollment (kỳ đăng ký, đăng ký lớp)...")
            enrollment_ids = seed_enrollment(
                session,
                academic_ids,
                cc_ids["course_class_ids"],
                auth_ids["student_ids"],
            )

            print("Đang seed grading (thành phần điểm, điểm)...")
            seed_grading(
                session,
                cc_ids["course_class_ids"],
                enrollment_ids["enrollment_ids"],
                auth_ids["admin_id"],
            )

            print("Đang seed notification (thông báo)...")
            seed_notification(
                session,
                auth_ids,
                cc_ids["course_class_ids"],
            )

            print("\n✅ Seed dữ liệu hoàn tất.")
            print(f"   - Tài khoản: 1 admin, 1 phòng đào tạo, "
                  f"{len(auth_ids['lecturer_ids'])} giảng viên, "
                  f"{len(auth_ids['student_ids'])} sinh viên")
            print(f"   - Mật khẩu chung: {PASSWORD}")
            print("   - Năm học: 2024-2025, 2 học kỳ")
            print(f"   - Môn học: {len(academic_ids['course_ids'])} môn")
            print(f"   - Lớp học: {len(cc_ids['course_class_ids'])} lớp")
            print(f"   - Đăng ký: {len(enrollment_ids['enrollment_ids'])} bản ghi")
            return 0
    except Exception as exc:  # noqa: BLE001 - seed script should report and exit
        print(f"Lỗi khi seed dữ liệu: {exc}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
