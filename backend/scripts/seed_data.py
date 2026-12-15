"""Seed a realistic development dataset for the learning management system.

Run from backend/:

    uv run --package backend python -m scripts.seed_data --yes

The script wipes the domain tables and rebuilds a coherent multi-year dataset:
four academic years, four student cohorts, curriculums, course classes,
schedules, sessions, exams, registration periods, enrollments, grades,
attendance, notifications and inboxes.

Every demo account shares the password in ``PASSWORD``. The administrator uses
``ADMIN_EMAIL``/``ADMIN_PASSWORD`` from ``backend/.env`` when present, so the
account created by ``scripts.seed_admin`` keeps working.
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import sqlalchemy as sa
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlmodel import Session

from app.core.config import app_config
from app.core.database import create_database_engine
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    CourseStatus,
    CurriculumStatus,
    SemesterStatus,
)
from app.modules.academic.infrastructure.persistence.models import (
    SqlModelAcademicYear,
    SqlModelCourse,
    SqlModelCoursePrerequisite,
    SqlModelCurriculum,
    SqlModelCurriculumCourse,
    SqlModelSemester,
)
from app.modules.auth.domain.types import (
    LecturerStatus,
    Role,
    StudentStatus,
    UserStatus,
)
from app.modules.auth.infrastructure.adapters.security_password import hash_password
from app.modules.auth.infrastructure.persistence.models import (
    SqlModelLecturer,
    SqlModelStudent,
    SqlModelUser,
)
from app.modules.course_class.domain.types import (
    AttendanceStatus,
    ClassSessionStatus,
    CourseClassStatus,
    ExamScheduleStatus,
    ExamType,
    GradingStatus,
    RoomStatus,
)
from app.modules.course_class.infrastructure.persistence.models import (
    SqlModelAttendance,
    SqlModelClassSchedule,
    SqlModelClassSession,
    SqlModelCourseClass,
    SqlModelExamSchedule,
    SqlModelLessonPeriod,
    SqlModelRoom,
    SqlModelTeachingAssignment,
)
from app.modules.enrollment.domain.types import (
    CourseResult,
    EnrollmentStatus,
    RegistrationPeriodStatus,
)
from app.modules.enrollment.infrastructure.persistence.models import (
    SqlModelEnrollment,
    SqlModelRegistrationPeriod,
)
from app.modules.grading.domain.types.grading_scale import letter_grade
from app.modules.grading.infrastructure.persistence.models import (
    SqlModelGrade,
    SqlModelGradeComponent,
)
from app.modules.notification.domain.models import (
    NotificationStatus,
    NotificationType,
)
from app.modules.notification.infrastructure.persistence.models import (
    SqlModelNotification,
    SqlModelNotificationRecipient,
)

PASSWORD = "Vovanduy@123"
TODAY = date.today()
NOW = datetime.now(UTC)
RNG = random.Random(20261215)

CURRENT_START_YEAR = TODAY.year if TODAY.month >= 8 else TODAY.year - 1
COHORT_YEARS = [CURRENT_START_YEAR - offset for offset in range(3, -1, -1)]

PROGRAM_SHORT = ("CNTT", "KTPM", "HTTT", "KHDL")
PROGRAM_CYCLE = (0, 0, 0, 1, 0, 2, 0, 1, 3, 2)

# ISO weekdays: 2 = Monday ... 6 = Friday.
TEACHING_DAYS = (2, 3, 4, 5, 6)
SLOT_STARTS = (1, 3, 5, 7, 9)
DEFAULT_COMPONENTS = (
    ("Điểm chuyên cần", Decimal(10)),
    ("Bài kiểm tra 1", Decimal(15)),
    ("Bài kiểm tra 2", Decimal(15)),
    ("Điểm thi", Decimal(60)),
)
COMPACT_COMPONENTS = (
    ("Điểm chuyên cần", Decimal(10)),
    ("Bài kiểm tra giữa kỳ", Decimal(30)),
    ("Điểm thi", Decimal(60)),
)
TOPICS = (
    "Giới thiệu môn học và đề cương",
    "Chương 1: Tổng quan và các khái niệm cơ bản",
    "Chương 2: Nền tảng lý thuyết",
    "Chương 2: Bài tập và thảo luận nhóm",
    "Chương 3: Phân tích bài toán thực tế",
    "Chương 3: Thực hành trên lớp",
    "Chương 4: Thiết kế và triển khai",
    "Ôn tập giữa kỳ",
    "Kiểm tra giữa kỳ",
    "Chương 5: Chuyên đề nâng cao",
    "Chương 5: Thực hành nhóm",
    "Chương 6: Ứng dụng và case study",
    "Chương 6: Báo cáo bài tập nhóm",
    "Ôn tập cuối kỳ",
    "Tổng kết môn học",
    "Hướng dẫn ôn thi cuối kỳ",
)

HO = (
    "Nguyễn",
    "Trần",
    "Lê",
    "Phạm",
    "Hoàng",
    "Huỳnh",
    "Phan",
    "Vũ",
    "Võ",
    "Đặng",
    "Bùi",
    "Đỗ",
    "Hồ",
    "Ngô",
    "Dương",
    "Lý",
)
DEM = (
    "Văn",
    "Thị",
    "Minh",
    "Hoàng",
    "Quang",
    "Thanh",
    "Ngọc",
    "Hữu",
    "Đức",
    "Thu",
    "Gia",
    "Khánh",
)
TEN = (
    "An",
    "Bình",
    "Chi",
    "Dũng",
    "Duy",
    "Giang",
    "Hà",
    "Hải",
    "Hằng",
    "Hiếu",
    "Hoa",
    "Hùng",
    "Hương",
    "Khánh",
    "Lan",
    "Linh",
    "Long",
    "Mai",
    "Nam",
    "Nga",
    "Ngân",
    "Nhung",
    "Phong",
    "Phúc",
    "Quân",
    "Quỳnh",
    "Sơn",
    "Tâm",
    "Thảo",
    "Thắng",
    "Thiện",
    "Trang",
    "Trung",
    "Tú",
    "Tùng",
    "Vân",
    "Việt",
    "Vy",
    "Yến",
)


class SeedConfig(BaseSettings):
    admin_email: str = "admin@husc.edu.vn"
    admin_password: SecretStr = SecretStr(PASSWORD)

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


@dataclass(frozen=True)
class AcademicYearInfo:
    id: UUID
    code: str
    start_year: int


@dataclass(frozen=True)
class SemesterInfo:
    id: UUID
    year_code: str
    year_start: int
    semester_no: int
    start: date
    end: date
    status: SemesterStatus

    @property
    def is_past(self) -> bool:
        return self.end < TODAY

    @property
    def is_current(self) -> bool:
        return self.start <= TODAY <= self.end

    @property
    def is_future(self) -> bool:
        return self.start > TODAY


@dataclass(frozen=True)
class CourseInfo:
    id: UUID
    key: str
    code: str
    name: str
    credits: int


@dataclass(frozen=True)
class CurriculumInfo:
    id: UUID
    code: str
    name: str
    courses_by_semester: dict[int, tuple[str, ...]]


@dataclass(frozen=True)
class StudentInfo:
    user_id: UUID
    code: str
    email: str
    cohort: int
    curriculum_code: str
    program_index: int
    status: StudentStatus


@dataclass(frozen=True)
class LecturerInfo:
    user_id: UUID
    code: str
    email: str


@dataclass(frozen=True)
class PlanItem:
    semester: SemesterInfo
    program_semester: int
    course_keys: tuple[str, ...]


@dataclass(frozen=True)
class SessionInfo:
    id: UUID
    session_date: date
    status: ClassSessionStatus


@dataclass(frozen=True)
class ClassInfo:
    id: UUID
    course_key: str
    semester: SemesterInfo
    program_semester: int
    lecturer_id: UUID
    room_id: UUID
    schedule_id: UUID
    schedule_start: date
    schedule_end: date
    sessions: tuple[SessionInfo, ...]


@dataclass(frozen=True)
class EnrollmentData:
    enrollment_ids: dict[UUID, SqlModelEnrollment]
    by_class: dict[UUID, list[UUID]]


COURSES = (
    (
        "mat1001",
        "MAT1001",
        "Giải tích",
        4,
        "Hàm số, giới hạn, đạo hàm, tích phân và ứng dụng.",
    ),
    (
        "mat1002",
        "MAT1002",
        "Đại số tuyến tính",
        3,
        "Ma trận, hệ phương trình, không gian vector.",
    ),
    (
        "mat1003",
        "MAT1003",
        "Xác suất thống kê",
        3,
        "Biến cố, biến ngẫu nhiên, thống kê suy diễn.",
    ),
    ("mat1004", "MAT1004", "Toán rời rạc", 3, "Logic, quan hệ, đồ thị và tổ hợp."),
    (
        "int1001",
        "INT1001",
        "Nhập môn lập trình",
        3,
        "Tư duy lập trình và ngôn ngữ Python.",
    ),
    (
        "int1002",
        "INT1002",
        "Kỹ thuật lập trình",
        3,
        "Cấu trúc chương trình, kiểm thử và gỡ lỗi.",
    ),
    (
        "int1003",
        "INT1003",
        "Cấu trúc dữ liệu và giải thuật",
        4,
        "Danh sách, cây, đồ thị và độ phức tạp.",
    ),
    (
        "int1004",
        "INT1004",
        "Cơ sở dữ liệu",
        3,
        "Mô hình quan hệ, SQL và thiết kế CSDL.",
    ),
    (
        "int1005",
        "INT1005",
        "Mạng máy tính",
        3,
        "Mô hình OSI, TCP/IP và an ninh mạng cơ bản.",
    ),
    (
        "int1006",
        "INT1006",
        "Hệ điều hành",
        3,
        "Tiến trình, bộ nhớ, hệ thống tệp và lập lịch.",
    ),
    (
        "int1007",
        "INT1007",
        "Kiến trúc máy tính",
        3,
        "Tổ chức máy tính, CPU, bộ nhớ và I/O.",
    ),
    (
        "int1008",
        "INT1008",
        "Lập trình hướng đối tượng",
        3,
        "Lớp, kế thừa, đa hình và thiết kế OOP.",
    ),
    (
        "int1009",
        "INT1009",
        "Phân tích và thiết kế hệ thống",
        3,
        "UML, yêu cầu và kiến trúc hệ thống.",
    ),
    (
        "int1010",
        "INT1010",
        "Công nghệ phần mềm",
        3,
        "Quy trình phát triển, kiểm thử và bảo trì.",
    ),
    (
        "int1011",
        "INT1011",
        "Trí tuệ nhân tạo",
        3,
        "Tìm kiếm, suy diễn và học máy cơ bản.",
    ),
    ("int1012", "INT1012", "Học máy", 3, "Hồi quy, phân loại, đánh giá mô hình."),
    (
        "int1013",
        "INT1013",
        "An toàn thông tin",
        3,
        "Mã hoá, xác thực và phòng chống tấn công.",
    ),
    (
        "int1014",
        "INT1014",
        "Phát triển ứng dụng web",
        3,
        "HTML, CSS, JavaScript và API hiện đại.",
    ),
    (
        "int1015",
        "INT1015",
        "Điện toán đám mây",
        3,
        "Ảo hoá, container và dịch vụ đám mây.",
    ),
    (
        "int1016",
        "INT1016",
        "Kho dữ liệu và OLAP",
        3,
        "Mô hình chiều, ETL và phân tích dữ liệu.",
    ),
    (
        "int1017",
        "INT1017",
        "Quản trị dự án CNTT",
        2,
        "Lập kế hoạch, tiến độ và quản lý rủi ro.",
    ),
    (
        "int1018",
        "INT1018",
        "Thực tập tốt nghiệp",
        4,
        "Thực tập tại doanh nghiệp và báo cáo kết quả.",
    ),
    (
        "int1019",
        "INT1019",
        "Đồ án tốt nghiệp",
        6,
        "Nghiên cứu và xây dựng sản phẩm tốt nghiệp.",
    ),
    (
        "int1020",
        "INT1020",
        "Kiểm thử phần mềm",
        3,
        "Kiểm thử đơn vị, tích hợp và tự động hoá.",
    ),
    (
        "int1021",
        "INT1021",
        "Hệ thống thông tin quản lý",
        3,
        "Mô hình thông tin và quy trình nghiệp vụ.",
    ),
    (
        "int1022",
        "INT1022",
        "Thương mại điện tử",
        3,
        "Mô hình kinh doanh số và thanh toán trực tuyến.",
    ),
    (
        "int1023",
        "INT1023",
        "Dữ liệu lớn",
        3,
        "Xử lý phân tán, Spark và lưu trữ dữ liệu lớn.",
    ),
    (
        "int1024",
        "INT1024",
        "Khai phá dữ liệu",
        3,
        "Luật kết hợp, phân cụm và phát hiện tri thức.",
    ),
    (
        "int1025",
        "INT1025",
        "Trực quan hoá dữ liệu",
        3,
        "Biểu diễn dữ liệu và dashboard tương tác.",
    ),
    (
        "int1026",
        "INT1026",
        "Lập trình di động",
        3,
        "Phát triển ứng dụng trên Android và iOS.",
    ),
    (
        "int1027",
        "INT1027",
        "Phát triển game",
        3,
        "Vòng đời game, vật lý và đồ hoạ 2D/3D.",
    ),
    (
        "int1028",
        "INT1028",
        "Blockchain và ứng dụng",
        3,
        "Hợp đồng thông minh và ứng dụng phi tập trung.",
    ),
    (
        "int1029",
        "INT1029",
        "Hệ hỗ trợ quyết định",
        3,
        "Mô hình ra quyết định và hệ chuyên gia.",
    ),
    (
        "int1030",
        "INT1030",
        "Phân tích dữ liệu chuỗi thời gian",
        3,
        "Mô hình ARIMA, LSTM và dự báo.",
    ),
    ("int1031", "INT1031", "Học sâu", 3, "Mạng nơ-ron, CNN, RNN và transformer."),
    (
        "int1032",
        "INT1032",
        "Kiến trúc hướng dịch vụ",
        3,
        "SOA, microservices và tích hợp hệ thống.",
    ),
    (
        "int1033",
        "INT1033",
        "Đảm bảo chất lượng phần mềm",
        3,
        "Tiêu chuẩn chất lượng và quy trình kiểm soát.",
    ),
    (
        "eng1001",
        "ENG1001",
        "Tiếng Anh B1",
        3,
        "Kỹ năng nghe, nói, đọc, viết trình độ B1.",
    ),
    (
        "eng1002",
        "ENG1002",
        "Tiếng Anh B2",
        3,
        "Tiếng Anh học thuật và giao tiếp trình độ B2.",
    ),
    (
        "pol1001",
        "POL1001",
        "Triết học Mác - Lênin",
        3,
        "Những nguyên lý cơ bản của triết học Mác - Lênin.",
    ),
    ("pol1002", "POL1002", "Tư tưởng Hồ Chí Minh", 2, "Hệ thống tư tưởng Hồ Chí Minh."),
    (
        "pol1003",
        "POL1003",
        "Pháp luật đại cương",
        2,
        "Nhà nước, pháp luật và quyền công dân.",
    ),
    (
        "eco1001",
        "ECO1001",
        "Kinh tế học đại cương",
        2,
        "Cung cầu, thị trường và chính sách kinh tế.",
    ),
)

COMMON_COURSES = (
    ("mat1001", 1, True, "Đại cương"),
    ("mat1002", 1, True, "Đại cương"),
    ("int1001", 1, True, "Cơ sở ngành"),
    ("eng1001", 1, True, "Đại cương"),
    ("pol1001", 1, True, "Đại cương"),
    ("mat1004", 2, True, "Đại cương"),
    ("int1002", 2, True, "Cơ sở ngành"),
    ("int1007", 2, True, "Cơ sở ngành"),
    ("eng1002", 2, True, "Đại cương"),
    ("pol1002", 2, True, "Đại cương"),
    ("int1003", 3, True, "Cơ sở ngành"),
    ("int1004", 3, True, "Cơ sở ngành"),
    ("int1005", 3, True, "Cơ sở ngành"),
    ("mat1003", 3, True, "Đại cương"),
    ("pol1003", 3, True, "Đại cương"),
    ("int1006", 4, True, "Cơ sở ngành"),
    ("int1008", 4, True, "Cơ sở ngành"),
    ("int1009", 4, True, "Cơ sở ngành"),
    ("int1010", 4, True, "Cơ sở ngành"),
    ("eco1001", 4, True, "Đại cương"),
)

PROGRAMS = (
    (
        "CNTT",
        "Công nghệ thông tin",
        COMMON_COURSES
        + (
            ("int1014", 5, True, "Chuyên ngành"),
            ("int1013", 5, True, "Chuyên ngành"),
            ("int1011", 5, True, "Chuyên ngành"),
            ("int1016", 6, True, "Chuyên ngành"),
            ("int1015", 6, True, "Chuyên ngành"),
            ("int1017", 6, True, "Chuyên ngành"),
            ("int1026", 6, False, "Chuyên ngành"),
            ("int1018", 7, True, "Tốt nghiệp"),
            ("int1020", 7, False, "Chuyên ngành"),
            ("int1028", 7, False, "Chuyên ngành"),
            ("int1019", 8, True, "Tốt nghiệp"),
        ),
    ),
    (
        "KTPM",
        "Kỹ thuật phần mềm",
        COMMON_COURSES
        + (
            ("int1014", 5, True, "Chuyên ngành"),
            ("int1020", 5, True, "Chuyên ngành"),
            ("int1017", 5, True, "Chuyên ngành"),
            ("int1015", 6, True, "Chuyên ngành"),
            ("int1033", 6, True, "Chuyên ngành"),
            ("int1026", 6, False, "Chuyên ngành"),
            ("int1018", 7, True, "Tốt nghiệp"),
            ("int1027", 7, False, "Chuyên ngành"),
            ("int1019", 8, True, "Tốt nghiệp"),
        ),
    ),
    (
        "HTTT",
        "Hệ thống thông tin",
        COMMON_COURSES
        + (
            ("int1014", 5, True, "Chuyên ngành"),
            ("int1021", 5, True, "Chuyên ngành"),
            ("int1016", 5, True, "Chuyên ngành"),
            ("int1022", 6, True, "Chuyên ngành"),
            ("int1032", 6, True, "Chuyên ngành"),
            ("int1017", 6, True, "Chuyên ngành"),
            ("int1018", 7, True, "Tốt nghiệp"),
            ("int1029", 7, False, "Chuyên ngành"),
            ("int1019", 8, True, "Tốt nghiệp"),
        ),
    ),
    (
        "KHDL",
        "Khoa học dữ liệu",
        COMMON_COURSES
        + (
            ("int1011", 5, True, "Chuyên ngành"),
            ("int1024", 5, True, "Chuyên ngành"),
            ("int1025", 5, True, "Chuyên ngành"),
            ("int1012", 6, True, "Chuyên ngành"),
            ("int1016", 6, True, "Chuyên ngành"),
            ("int1023", 6, True, "Chuyên ngành"),
            ("int1031", 6, False, "Chuyên ngành"),
            ("int1018", 7, True, "Tốt nghiệp"),
            ("int1030", 7, False, "Chuyên ngành"),
            ("int1019", 8, True, "Tốt nghiệp"),
        ),
    ),
)

PREREQUISITES = (
    ("int1002", "int1001", "D"),
    ("int1003", "int1002", "D"),
    ("int1004", "int1003", "D"),
    ("int1005", "int1002", "D"),
    ("int1006", "int1007", "D"),
    ("int1008", "int1002", "D"),
    ("int1009", "int1004", "D"),
    ("int1010", "int1009", "D"),
    ("int1011", "int1003", "D"),
    ("int1012", "int1011", "D"),
    ("int1014", "int1004", "D"),
    ("int1015", "int1006", "D"),
    ("int1016", "int1004", "D"),
    ("int1020", "int1010", "D"),
    ("int1023", "int1004", "D"),
    ("int1024", "mat1003", "D"),
    ("int1025", "int1024", "D"),
    ("int1019", "int1018", "D"),
)

LECTURERS = (
    ("GV001", "PGS.TS. Nguyễn Văn An", "PGS.TS."),
    ("GV002", "TS. Trần Thị Bình", "TS."),
    ("GV003", "TS. Lê Hoàng Cường", "TS."),
    ("GV004", "ThS. Phạm Thị Dung", "ThS."),
    ("GV005", "ThS. Hoàng Văn Em", "ThS."),
    ("GV006", "TS. Võ Thị Phương", "TS."),
    ("GV007", "ThS. Đặng Minh Quân", "ThS."),
    ("GV008", "TS. Bùi Thị Hạnh", "TS."),
    ("GV009", "ThS. Ngô Văn Khánh", "ThS."),
    ("GV010", "TS. Dương Thị Lan", "TS."),
    ("GV011", "ThS. Đinh Văn Minh", "ThS."),
    ("GV012", "TS. Lý Thị Ngọc", "TS."),
    ("GV013", "ThS. Trương Văn Phúc", "ThS."),
    ("GV014", "ThS. Mai Thị Quỳnh", "ThS."),
    ("GV015", "TS. Hồ Văn Sơn", "TS."),
)

COURSE_LECTURER = {
    "mat1001": 3,
    "mat1002": 3,
    "mat1003": 3,
    "mat1004": 3,
    "int1001": 0,
    "int1002": 0,
    "int1003": 0,
    "int1004": 1,
    "int1005": 2,
    "int1006": 2,
    "int1007": 12,
    "int1008": 0,
    "int1009": 7,
    "int1010": 7,
    "int1011": 5,
    "int1012": 5,
    "int1013": 14,
    "int1014": 6,
    "int1015": 6,
    "int1016": 1,
    "int1017": 8,
    "int1018": 8,
    "int1019": 7,
    "int1020": 7,
    "int1021": 8,
    "int1022": 8,
    "int1023": 9,
    "int1024": 9,
    "int1025": 9,
    "int1026": 6,
    "int1027": 6,
    "int1028": 14,
    "int1029": 8,
    "int1030": 9,
    "int1031": 5,
    "int1032": 8,
    "int1033": 7,
    "eng1001": 4,
    "eng1002": 4,
    "pol1001": 10,
    "pol1002": 10,
    "pol1003": 10,
    "eco1001": 11,
}

ROOMS = (
    ("A101", "Tòa A", 60, RoomStatus.AVAILABLE),
    ("A102", "Tòa A", 50, RoomStatus.AVAILABLE),
    ("A201", "Tòa A", 40, RoomStatus.AVAILABLE),
    ("A202", "Tòa A", 40, RoomStatus.AVAILABLE),
    ("B101", "Tòa B", 100, RoomStatus.AVAILABLE),
    ("B102", "Tòa B", 60, RoomStatus.AVAILABLE),
    ("B201", "Tòa B", 40, RoomStatus.AVAILABLE),
    ("C101", "Tòa C", 30, RoomStatus.AVAILABLE),
    ("C102", "Tòa C", 30, RoomStatus.UNAVAILABLE),
    ("D201", "Tòa D", 40, RoomStatus.AVAILABLE),
    ("D202", "Tòa D", 40, RoomStatus.AVAILABLE),
    ("E101", "Hội trường E", 120, RoomStatus.AVAILABLE),
)

LESSON_PERIODS = (
    (1, "Tiết 1", time(7, 0), time(7, 45)),
    (2, "Tiết 2", time(7, 50), time(8, 35)),
    (3, "Tiết 3", time(8, 45), time(9, 30)),
    (4, "Tiết 4", time(9, 35), time(10, 20)),
    (5, "Tiết 5", time(10, 30), time(11, 15)),
    (6, "Tiết 6", time(12, 30), time(13, 15)),
    (7, "Tiết 7", time(13, 20), time(14, 5)),
    (8, "Tiết 8", time(14, 10), time(14, 55)),
    (9, "Tiết 9", time(15, 5), time(15, 50)),
    (10, "Tiết 10", time(15, 55), time(16, 40)),
)


def _hash(password: str) -> str:
    result = hash_password(password)
    hashed = result.value_or(None)
    if hashed is None:
        raise RuntimeError("Could not hash the demo password.")
    return hashed


def _dt(day: date, hour: int = 8) -> datetime:
    return datetime.combine(day, time(hour, 0), tzinfo=UTC)


def _semester_dates(year_start: int, semester_no: int) -> tuple[date, date]:
    if semester_no == 1:
        return date(year_start, 8, 15), date(year_start, 12, 31)
    return date(year_start + 1, 1, 5), date(year_start + 1, 5, 31)


def _registration_dates(year_start: int, semester_no: int) -> tuple[date, date, date]:
    if semester_no == 1:
        return date(year_start, 7, 1), date(year_start, 7, 20), date(year_start, 7, 27)
    return (
        date(year_start, 11, 25),
        date(year_start, 12, 20),
        date(year_start, 12, 27),
    )


def _first_weekday(start: date, weekday: int) -> date:
    return start + timedelta(days=(weekday - start.isoweekday()) % 7)


def _random_datetime(start: datetime, end: datetime) -> datetime:
    if end <= start:
        return start
    return start + (end - start) * RNG.random()


def _student_name(index: int) -> str:
    ho = HO[index % len(HO)]
    dem = DEM[(index // len(HO)) % len(DEM)]
    ten = TEN[(index * 7 + index // 5) % len(TEN)]
    return f"{ho} {dem} {ten}"


def _score_for(component_name: str, weak: bool = False) -> Decimal:
    if "chuyên cần" in component_name:
        mean, sigma = (6.4, 1.1) if weak else (8.4, 0.8)
    elif component_name == "Điểm thi":
        mean, sigma = (3.1, 1.4) if weak else (7.1, 1.3)
    else:
        mean, sigma = (4.4, 1.3) if weak else (7.4, 1.2)
    value = min(10.0, max(0.0, RNG.gauss(mean, sigma)))
    return Decimal(str(round(value, 1)))


def _delete_all(session: Session) -> None:
    """Delete every domain row in foreign-key-safe order."""
    tables = (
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
    )
    for table in tables:
        session.connection().execute(sa.text(f'DELETE FROM "{table}"'))
    session.flush()


def _seed_academic(
    session: Session,
) -> tuple[
    dict[str, AcademicYearInfo],
    dict[tuple[str, int], SemesterInfo],
    dict[str, CourseInfo],
    dict[str, CurriculumInfo],
]:
    years: dict[str, AcademicYearInfo] = {}
    for offset in range(-3, 1):
        start_year = CURRENT_START_YEAR + offset
        code = f"{start_year}-{start_year + 1}"
        start_date = date(start_year, 8, 1)
        end_date = date(start_year + 1, 7, 31)
        if end_date < TODAY:
            status = AcademicYearStatus.CLOSED
        elif start_date > TODAY:
            status = AcademicYearStatus.PLANNED
        else:
            status = AcademicYearStatus.ACTIVE
        year_id = uuid4()
        session.add(
            SqlModelAcademicYear(
                id=year_id,
                code=code,
                start_year=start_year,
                end_year=start_year + 1,
                start_date=start_date,
                end_date=end_date,
                status=status,
            )
        )
        years[code] = AcademicYearInfo(year_id, code, start_year)

    session.flush()

    semesters: dict[tuple[str, int], SemesterInfo] = {}
    for year in years.values():
        for semester_no in (1, 2):
            start, end = _semester_dates(year.start_year, semester_no)
            if end < TODAY:
                status = SemesterStatus.CLOSED
            elif start > TODAY:
                status = SemesterStatus.PLANNED
            else:
                status = SemesterStatus.ACTIVE
            semester_id = uuid4()
            session.add(
                SqlModelSemester(
                    id=semester_id,
                    academic_year_id=year.id,
                    semester_no=semester_no,
                    name=f"Học kỳ {'I' if semester_no == 1 else 'II'} {year.code}",
                    start_date=start,
                    end_date=end,
                    status=status,
                )
            )
            semesters[(year.code, semester_no)] = SemesterInfo(
                semester_id, year.code, year.start_year, semester_no, start, end, status
            )

    courses: dict[str, CourseInfo] = {}
    for key, code, name, credits, description in COURSES:
        course_id = uuid4()
        session.add(
            SqlModelCourse(
                id=course_id,
                code=code,
                name=name,
                credits=credits,
                description=description,
                status=CourseStatus.ACTIVE,
                created_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
                updated_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
            )
        )
        courses[key] = CourseInfo(course_id, key, code, name, credits)

    session.flush()

    curriculums: dict[str, CurriculumInfo] = {}
    curriculum_rows: list[SqlModelCurriculum] = []
    mappings_by_code: dict[str, tuple[tuple[str, int, bool, str], ...]] = {}
    for code, name, mappings in PROGRAMS:
        credits = sum(courses[key].credits for key, _, _, _ in mappings)
        curriculum_id = uuid4()
        curriculum_rows.append(
            SqlModelCurriculum(
                id=curriculum_id,
                code=code,
                name=name,
                version_no=1,
                total_credits=credits,
                status=CurriculumStatus.ACTIVE,
                created_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
                updated_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
            )
        )
        by_semester: dict[int, list[str]] = defaultdict(list)
        for course_key, semester_no, _, _ in mappings:
            by_semester[semester_no].append(course_key)
        curriculums[code] = CurriculumInfo(
            curriculum_id,
            code,
            name,
            {semester: tuple(keys) for semester, keys in by_semester.items()},
        )
        mappings_by_code[code] = mappings

    session.add_all(curriculum_rows)
    session.flush()

    for code, mappings in mappings_by_code.items():
        for course_key, semester_no, is_required, group in mappings:
            session.add(
                SqlModelCurriculumCourse(
                    curriculum_id=curriculums[code].id,
                    course_id=courses[course_key].id,
                    recommended_semester=semester_no,
                    is_required=is_required,
                    course_group=group,
                )
            )

    for course_key, prerequisite_key, minimum_grade in PREREQUISITES:
        session.add(
            SqlModelCoursePrerequisite(
                course_id=courses[course_key].id,
                prerequisite_course_id=courses[prerequisite_key].id,
                minimum_grade=minimum_grade,
            )
        )

    session.flush()
    return years, semesters, courses, curriculums


def _seed_rooms_and_periods(session: Session) -> dict[str, UUID]:
    for period_no, name, start_time, end_time in LESSON_PERIODS:
        session.add(
            SqlModelLessonPeriod(
                period_no=period_no,
                name=name,
                start_time=start_time,
                end_time=end_time,
            )
        )

    room_ids: dict[str, UUID] = {}
    for code, building, capacity, status in ROOMS:
        room_id = uuid4()
        session.add(
            SqlModelRoom(
                id=room_id,
                code=code,
                building=building,
                capacity=capacity,
                status=status,
            )
        )
        room_ids[code] = room_id
    session.flush()
    return room_ids


def _seed_users(
    session: Session,
    curriculums: dict[str, CurriculumInfo],
    config: SeedConfig,
) -> tuple[UUID, list[UUID], list[LecturerInfo], list[StudentInfo]]:
    demo_hash = _hash(PASSWORD)
    admin_email = config.admin_email.strip().lower() or "admin@husc.edu.vn"
    admin_password = config.admin_password.get_secret_value() or PASSWORD
    admin_hash = demo_hash if admin_password == PASSWORD else _hash(admin_password)

    user_rows: list[SqlModelUser] = []
    lecturer_rows: list[SqlModelLecturer] = []
    student_rows: list[SqlModelStudent] = []

    admin_id = uuid4()
    user_rows.append(
        SqlModelUser(
            id=admin_id,
            role=Role.ADMIN,
            email=admin_email,
            password_hash=admin_hash,
            full_name="Quản trị hệ thống",
            status=UserStatus.ACTIVE,
            created_at=_dt(date(CURRENT_START_YEAR - 3, 5, 1)),
            updated_at=_dt(date(CURRENT_START_YEAR - 3, 5, 1)),
        )
    )

    academic_affairs_ids: list[UUID] = []
    for index, full_name in enumerate(
        ("Trần Thị Phòng Đào Tạo", "Nguyễn Văn Công Tác Sinh Viên"), start=1
    ):
        user_id = uuid4()
        user_rows.append(
            SqlModelUser(
                id=user_id,
                role=Role.ACADEMIC_AFFAIRS,
                email=f"aa{index:02d}@husc.edu.vn",
                password_hash=demo_hash,
                full_name=full_name,
                status=UserStatus.ACTIVE,
                created_at=_dt(date(CURRENT_START_YEAR - 3, 5, 2)),
                updated_at=_dt(date(CURRENT_START_YEAR - 3, 5, 2)),
            )
        )
        academic_affairs_ids.append(user_id)

    lecturers: list[LecturerInfo] = []
    for index, (code, full_name, title) in enumerate(LECTURERS, start=1):
        user_id = uuid4()
        email = f"gv{index:03d}@husc.edu.vn"
        user_rows.append(
            SqlModelUser(
                id=user_id,
                role=Role.LECTURER,
                email=email,
                password_hash=demo_hash,
                full_name=full_name,
                status=UserStatus.ACTIVE,
                created_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
                updated_at=_dt(date(CURRENT_START_YEAR - 3, 6, 1)),
            )
        )
        lecturer_rows.append(
            SqlModelLecturer(
                user_id=user_id,
                lecturer_code=code,
                academic_title=title,
                status=LecturerStatus.INACTIVE
                if index == len(LECTURERS)
                else LecturerStatus.ACTIVE,
            )
        )
        lecturers.append(LecturerInfo(user_id, code, email))

    students: list[StudentInfo] = []
    cohort_sizes = (20, 22, 20, 18)
    for cohort, size in zip(COHORT_YEARS, cohort_sizes, strict=True):
        for index in range(size):
            program_index = PROGRAM_CYCLE[index % len(PROGRAM_CYCLE)]
            curriculum_code = PROGRAM_SHORT[program_index]
            student_code = f"{cohort % 100:02d}{curriculum_code}{index + 1:03d}"
            email = f"{student_code.lower()}@husc.edu.vn"
            full_name = _student_name(index + (cohort - COHORT_YEARS[0]) * 37)
            student_status = StudentStatus.ACTIVE
            user_status = UserStatus.ACTIVE
            if cohort == CURRENT_START_YEAR - 3 and index == 18:
                student_status = StudentStatus.SUSPENDED
            elif cohort == CURRENT_START_YEAR - 3 and index == 19:
                student_status = StudentStatus.DROPPED
            elif cohort == CURRENT_START_YEAR - 2 and index == 21:
                student_status = StudentStatus.SUSPENDED
            elif cohort == CURRENT_START_YEAR - 1 and index == 19:
                student_status = StudentStatus.DROPPED
            if cohort == CURRENT_START_YEAR - 2 and index == 3:
                user_status = UserStatus.LOCKED
            elif cohort == CURRENT_START_YEAR - 1 and index == 5:
                user_status = UserStatus.DISABLED

            user_id = uuid4()
            created_at = _dt(date(cohort, 8, 20), 9)
            user_rows.append(
                SqlModelUser(
                    id=user_id,
                    role=Role.STUDENT,
                    email=email,
                    password_hash=demo_hash,
                    full_name=full_name,
                    status=user_status,
                    created_at=created_at,
                    updated_at=created_at,
                )
            )
            student_rows.append(
                SqlModelStudent(
                    user_id=user_id,
                    curriculum_id=curriculums[curriculum_code].id,
                    student_code=student_code,
                    enrollment_date=date(cohort, 9, 5),
                    status=student_status,
                )
            )
            students.append(
                StudentInfo(
                    user_id,
                    student_code,
                    email,
                    cohort,
                    curriculum_code,
                    program_index,
                    student_status,
                )
            )

    session.add_all(user_rows)
    session.flush()
    session.add_all(lecturer_rows)
    session.add_all(student_rows)
    session.flush()
    return admin_id, academic_affairs_ids, lecturers, students


def _build_plans(
    students: list[StudentInfo],
    semesters: dict[tuple[str, int], SemesterInfo],
    curriculums: dict[str, CurriculumInfo],
) -> dict[UUID, list[PlanItem]]:
    ordered = sorted(
        semesters.values(), key=lambda item: (item.year_start, item.semester_no)
    )
    plans: dict[UUID, list[PlanItem]] = {}
    for student in students:
        items: list[PlanItem] = []
        for semester in ordered:
            if semester.year_start < student.cohort:
                continue
            if semester.year_start > CURRENT_START_YEAR:
                continue
            program_semester = (semester.year_start - student.cohort) * 2
            program_semester += semester.semester_no
            if program_semester > 8:
                continue
            course_keys = curriculums[student.curriculum_code].courses_by_semester.get(
                program_semester, ()
            )
            if course_keys:
                items.append(PlanItem(semester, program_semester, course_keys))
        plans[student.user_id] = items
    return plans


def _allocate_slot(
    lecturer_id: UUID,
    capacity: int,
    rooms: list[tuple[UUID, int]],
    busy_lecturer: set[tuple[UUID, int, int]],
    busy_room: set[tuple[UUID, int, int]],
    student_ids: list[UUID],
    busy_student: dict[UUID, set[tuple[int, int]]],
) -> tuple[UUID, int, int]:
    slots = [(day, start) for day in TEACHING_DAYS for start in SLOT_STARTS]
    RNG.shuffle(slots)
    for day, start in slots:
        if (lecturer_id, day, start) in busy_lecturer:
            continue
        if any((day, start) in busy_student[student] for student in student_ids):
            continue
        for room_id, room_capacity in rooms:
            if room_capacity < capacity:
                continue
            if (room_id, day, start) in busy_room:
                continue
            busy_lecturer.add((lecturer_id, day, start))
            busy_room.add((room_id, day, start))
            for student in student_ids:
                busy_student[student].add((day, start))
            return room_id, day, start

    # Fall back to ignoring student overlaps only if the timetable is saturated.
    for day, start in slots:
        if (lecturer_id, day, start) in busy_lecturer:
            continue
        for room_id, room_capacity in rooms:
            if room_capacity < capacity:
                continue
            if (room_id, day, start) in busy_room:
                continue
            busy_lecturer.add((lecturer_id, day, start))
            busy_room.add((room_id, day, start))
            for student in student_ids:
                busy_student[student].add((day, start))
            return room_id, day, start

    room_id, _ = max(rooms, key=lambda item: item[1])
    day, start = slots[0]
    busy_lecturer.add((lecturer_id, day, start))
    busy_room.add((room_id, day, start))
    for student in student_ids:
        busy_student[student].add((day, start))
    return room_id, day, start


def _seed_classes(
    session: Session,
    plans: dict[UUID, list[PlanItem]],
    students: list[StudentInfo],
    lecturers: list[LecturerInfo],
    courses: dict[str, CourseInfo],
    semesters: dict[tuple[str, int], SemesterInfo],
    room_ids: dict[str, UUID],
) -> dict[tuple[str, int, int, str], ClassInfo]:
    student_by_id = {student.user_id: student for student in students}
    offerings: dict[tuple[str, int, int, str], list[UUID]] = defaultdict(list)
    for student_id, items in plans.items():
        student = student_by_id[student_id]
        for item in items:
            if (
                item.semester.end >= TODAY
                and student.status is not StudentStatus.ACTIVE
            ):
                continue
            for course_key in item.course_keys:
                offerings[
                    (
                        item.semester.year_code,
                        item.semester.semester_no,
                        item.program_semester,
                        course_key,
                    )
                ].append(student_id)

    rooms = [
        (room_ids[code], capacity)
        for code, _, capacity, status in ROOMS
        if status is RoomStatus.AVAILABLE
    ]
    rooms.sort(key=lambda item: item[1])

    classes: dict[tuple[str, int, int, str], ClassInfo] = {}
    semester_keys = sorted(
        {(key[0], key[1]) for key in offerings},
        key=lambda item: (int(item[0][:4]), item[1]),
    )
    for semester_key in semester_keys:
        year_code, semester_no = semester_key
        semester_info = semesters[semester_key]

        busy_lecturer: set[tuple[UUID, int, int]] = set()
        busy_room: set[tuple[UUID, int, int]] = set()
        busy_student: dict[UUID, set[tuple[int, int]]] = defaultdict(set)
        semester_offerings = [
            (key, student_ids)
            for key, student_ids in offerings.items()
            if key[0] == year_code and key[1] == semester_no
        ]
        semester_offerings.sort(key=lambda item: (item[0][2], item[0][3]))
        class_rows: list[SqlModelCourseClass] = []
        assignment_rows: list[SqlModelTeachingAssignment] = []
        schedule_rows: list[SqlModelClassSchedule] = []
        session_rows: list[SqlModelClassSession] = []
        exam_rows: list[SqlModelExamSchedule] = []
        for (_, _, program_semester, course_key), student_ids in semester_offerings:
            course = courses[course_key]
            lecturer = lecturers[COURSE_LECTURER.get(course_key, 0)]
            capacity = max(30, len(student_ids) + 10)
            room_id, day, start_period = _allocate_slot(
                lecturer.user_id,
                capacity,
                rooms,
                busy_lecturer,
                busy_room,
                student_ids,
                busy_student,
            )
            end_period = min(start_period + 1, 10)
            class_id = uuid4()
            schedule_id = uuid4()
            class_code = (
                f"{course.code}.{semester_info.year_start}."
                f"{semester_info.semester_no}.{program_semester:02d}"
            )
            if semester_info.is_past:
                class_status = CourseClassStatus.CLOSED
                grading_status = GradingStatus.FINALIZED
                finalized_by = lecturer.user_id
                finalized_at = _dt(semester_info.end + timedelta(days=10), 10)
            else:
                class_status = CourseClassStatus.OPEN
                grading_status = GradingStatus.DRAFT
                finalized_by = None
                finalized_at = None

            class_rows.append(
                SqlModelCourseClass(
                    id=class_id,
                    course_id=course.id,
                    semester_id=semester_info.id,
                    class_code=class_code,
                    capacity=capacity,
                    status=class_status,
                    grading_status=grading_status,
                    finalized_by=finalized_by,
                    finalized_at=finalized_at,
                    created_at=_dt(semester_info.start - timedelta(days=30), 10),
                    updated_at=_dt(semester_info.start - timedelta(days=30), 10),
                )
            )
            assignment_rows.append(
                SqlModelTeachingAssignment(
                    course_class_id=class_id,
                    lecturer_id=lecturer.user_id,
                    assigned_at=_dt(semester_info.start - timedelta(days=20), 9),
                )
            )

            schedule_start = _first_weekday(semester_info.start, day)
            schedule_end = min(
                schedule_start + timedelta(weeks=15),
                semester_info.end - timedelta(days=7),
            )
            schedule_rows.append(
                SqlModelClassSchedule(
                    id=schedule_id,
                    course_class_id=class_id,
                    room_id=room_id,
                    day_of_week=day,
                    start_period_no=start_period,
                    end_period_no=end_period,
                    start_date=schedule_start,
                    end_date=schedule_end,
                )
            )

            sessions: list[SessionInfo] = []
            for week in range(16):
                session_date = schedule_start + timedelta(weeks=week)
                if session_date > schedule_end:
                    break
                if session_date < TODAY:
                    session_status = ClassSessionStatus.COMPLETED
                else:
                    session_status = ClassSessionStatus.SCHEDULED
                if RNG.random() < 0.02:
                    session_status = ClassSessionStatus.CANCELLED
                session_id = uuid4()
                session_rows.append(
                    SqlModelClassSession(
                        id=session_id,
                        course_class_id=class_id,
                        class_schedule_id=schedule_id,
                        lecturer_id=lecturer.user_id,
                        room_id=room_id,
                        start_period_no=start_period,
                        end_period_no=end_period,
                        session_date=session_date,
                        topic=TOPICS[week % len(TOPICS)],
                        status=session_status,
                    )
                )
                sessions.append(SessionInfo(session_id, session_date, session_status))

            midterm_date = schedule_start + timedelta(weeks=7, days=2)
            final_date = semester_info.end - timedelta(days=5)
            if final_date <= midterm_date:
                final_date = midterm_date + timedelta(weeks=4)
            for exam_type, exam_date, start, end in (
                (ExamType.MIDTERM, midterm_date, 1, 2),
                (ExamType.FINAL, final_date, 1, 3),
            ):
                exam_status = (
                    ExamScheduleStatus.COMPLETED
                    if exam_date < TODAY
                    else ExamScheduleStatus.SCHEDULED
                )
                exam_rows.append(
                    SqlModelExamSchedule(
                        id=uuid4(),
                        course_class_id=class_id,
                        room_id=room_id,
                        start_period_no=start,
                        end_period_no=end,
                        type=exam_type,
                        exam_date=exam_date,
                        status=exam_status,
                    )
                )

            classes[(year_code, semester_no, program_semester, course_key)] = ClassInfo(
                class_id,
                course_key,
                semester_info,
                program_semester,
                lecturer.user_id,
                room_id,
                schedule_id,
                schedule_start,
                schedule_end,
                tuple(sessions),
            )

        session.add_all(class_rows)
        session.flush()
        session.add_all(assignment_rows)
        session.add_all(schedule_rows)
        session.flush()
        session.add_all(session_rows)
        session.add_all(exam_rows)
        session.flush()

    return classes


def _seed_registration_and_enrollments(
    session: Session,
    plans: dict[UUID, list[PlanItem]],
    students: list[StudentInfo],
    classes: dict[tuple[str, int, int, str], ClassInfo],
) -> EnrollmentData:
    periods: dict[
        tuple[str, int], tuple[UUID, datetime, datetime, RegistrationPeriodStatus]
    ] = {}
    for items in plans.values():
        for item in items:
            semester = item.semester
            key = (semester.year_code, semester.semester_no)
            if key in periods:
                continue
            start_day, end_day, cancel_day = _registration_dates(
                semester.year_start, semester.semester_no
            )
            start_at = _dt(start_day)
            end_at = _dt(end_day, 17)
            cancel_until = _dt(cancel_day, 17)
            if end_at < NOW:
                status = RegistrationPeriodStatus.CLOSED
            elif start_at > NOW:
                status = RegistrationPeriodStatus.SCHEDULED
            else:
                status = RegistrationPeriodStatus.OPEN
            period_id = uuid4()
            session.add(
                SqlModelRegistrationPeriod(
                    id=period_id,
                    semester_id=semester.id,
                    name=f"Đăng ký học phần học kỳ "
                    f"{'I' if semester.semester_no == 1 else 'II'} "
                    f"năm học {semester.year_code}",
                    start_at=start_at,
                    end_at=end_at,
                    cancel_until=cancel_until,
                    max_credits=24,
                    status=status,
                )
            )
            periods[key] = (period_id, start_at, end_at, status)
    session.flush()

    enrollment_rows: dict[UUID, SqlModelEnrollment] = {}
    by_class: dict[UUID, list[UUID]] = defaultdict(list)
    for student in students:
        for item in plans[student.user_id]:
            semester = item.semester
            period_id, start_at, end_at, period_status = periods[
                (semester.year_code, semester.semester_no)
            ]
            if (
                semester.is_future
                and period_status is not RegistrationPeriodStatus.OPEN
            ):
                continue
            if semester.is_future and RNG.random() < 0.15:
                continue
            if semester.end >= TODAY and student.status is not StudentStatus.ACTIVE:
                continue
            registered_at = _random_datetime(start_at, min(end_at, NOW))
            for course_key in item.course_keys:
                class_info = classes.get(
                    (
                        semester.year_code,
                        semester.semester_no,
                        item.program_semester,
                        course_key,
                    )
                )
                if class_info is None:
                    continue
                cancelled = RNG.random() < 0.012
                if cancelled:
                    status = EnrollmentStatus.CANCELLED
                    cancelled_at = registered_at + timedelta(days=RNG.randint(1, 4))
                elif semester.is_past:
                    status = EnrollmentStatus.COMPLETED
                    cancelled_at = None
                else:
                    status = EnrollmentStatus.REGISTERED
                    cancelled_at = None
                enrollment_id = uuid4()
                row = SqlModelEnrollment(
                    id=enrollment_id,
                    student_id=student.user_id,
                    course_class_id=class_info.id,
                    registration_period_id=period_id,
                    status=status,
                    registered_at=registered_at,
                    cancelled_at=cancelled_at,
                    final_score=None,
                    letter_grade=None,
                    result=None,
                )
                session.add(row)
                enrollment_rows[enrollment_id] = row
                if not cancelled:
                    by_class[class_info.id].append(enrollment_id)
    session.flush()
    return EnrollmentData(enrollment_ids=enrollment_rows, by_class=by_class)


def _seed_grading(
    session: Session,
    classes: dict[tuple[str, int, int, str], ClassInfo],
    enrollments: EnrollmentData,
) -> None:
    for class_info in classes.values():
        semester = class_info.semester
        if semester.is_future:
            continue
        if semester.is_current and RNG.random() < 0.15:
            continue

        components = DEFAULT_COMPONENTS if RNG.random() < 0.8 else COMPACT_COMPONENTS
        component_rows: list[tuple[str, UUID, Decimal]] = []
        for order, (name, weight) in enumerate(components, start=1):
            component_id = uuid4()
            session.add(
                SqlModelGradeComponent(
                    id=component_id,
                    course_class_id=class_info.id,
                    name=name,
                    weight=weight,
                    max_score=Decimal(10),
                    display_order=order,
                )
            )
            component_rows.append((name, component_id, weight))

        session.flush()

        for enrollment_id in enrollments.by_class.get(class_info.id, []):
            row = enrollments.enrollment_ids[enrollment_id]
            incomplete = semester.is_past and RNG.random() < 0.01
            weak = RNG.random() < 0.04
            scores: dict[str, Decimal] = {}
            for name, component_id, _ in component_rows:
                if incomplete and name == "Điểm thi":
                    continue
                if semester.is_current and name == "Điểm thi":
                    continue
                score = _score_for(name, weak)
                scores[name] = score
                session.add(
                    SqlModelGrade(
                        enrollment_id=enrollment_id,
                        grade_component_id=component_id,
                        score=score,
                        updated_by=class_info.lecturer_id,
                        updated_at=(
                            _dt(semester.end + timedelta(days=7), 15)
                            if semester.is_past
                            else NOW - timedelta(days=RNG.randint(0, 10))
                        ),
                    )
                )

            if semester.is_past:
                row.status = EnrollmentStatus.COMPLETED
                if incomplete:
                    row.final_score = None
                    row.letter_grade = None
                    row.result = CourseResult.INCOMPLETE
                else:
                    total = sum(
                        (
                            scores.get(name, Decimal(0)) * weight
                            for name, _, weight in component_rows
                        ),
                        Decimal(0),
                    )
                    final = (total / Decimal(100)).quantize(Decimal("0.01"))
                    grade = letter_grade(final)
                    row.final_score = final
                    row.letter_grade = grade
                    row.result = (
                        CourseResult.PASS if grade != "F" else CourseResult.FAIL
                    )
            else:
                row.status = EnrollmentStatus.REGISTERED
                row.final_score = None
                row.letter_grade = None
                row.result = None

        if semester.is_past:
            class_row = session.get(SqlModelCourseClass, class_info.id)
            if class_row is not None:
                class_row.grading_status = GradingStatus.FINALIZED
                class_row.finalized_by = class_info.lecturer_id
                class_row.finalized_at = _dt(semester.end + timedelta(days=10), 10)
                class_row.updated_at = class_row.finalized_at

    session.flush()


def _seed_attendance(
    session: Session,
    classes: dict[tuple[str, int, int, str], ClassInfo],
    enrollments: EnrollmentData,
) -> None:
    rows: list[SqlModelAttendance] = []
    statuses = (
        AttendanceStatus.PRESENT,
        AttendanceStatus.LATE,
        AttendanceStatus.EXCUSED,
        AttendanceStatus.ABSENT,
    )
    weights = (0.86, 0.06, 0.05, 0.03)
    notes = {
        AttendanceStatus.PRESENT: "",
        AttendanceStatus.LATE: "Đi muộn",
        AttendanceStatus.EXCUSED: "Có phép",
        AttendanceStatus.ABSENT: "Không phép",
    }
    for class_info in classes.values():
        enrollment_ids = enrollments.by_class.get(class_info.id, [])
        if not enrollment_ids:
            continue
        for session_info in class_info.sessions:
            if session_info.status is not ClassSessionStatus.COMPLETED:
                continue
            marked_at = _dt(session_info.session_date, 17)
            for enrollment_id in enrollment_ids:
                attendance_status = RNG.choices(statuses, weights=weights, k=1)[0]
                rows.append(
                    SqlModelAttendance(
                        class_session_id=session_info.id,
                        enrollment_id=enrollment_id,
                        status=attendance_status,
                        note=notes[attendance_status],
                        marked_by=class_info.lecturer_id,
                        marked_at=marked_at,
                        updated_at=marked_at,
                    )
                )
            if len(rows) >= 5000:
                session.add_all(rows)
                session.flush()
                rows.clear()
    if rows:
        session.add_all(rows)
        session.flush()


def _add_notification(
    session: Session,
    *,
    sender_id: UUID,
    notification_type: NotificationType,
    title: str,
    content: str,
    created_at: datetime,
    recipients: list[UUID],
    status: NotificationStatus = NotificationStatus.PUBLISHED,
    course_class_id: UUID | None = None,
    read_ratio: float = 0.6,
) -> None:
    notification_id = uuid4()
    published_at = (
        created_at + timedelta(hours=1)
        if status is not NotificationStatus.DRAFT
        else None
    )
    session.add(
        SqlModelNotification(
            id=notification_id,
            sender_id=sender_id,
            course_class_id=course_class_id,
            type=notification_type,
            title=title,
            content=content,
            status=status,
            published_at=published_at,
            created_at=created_at,
            updated_at=created_at,
        )
    )
    if status is NotificationStatus.DRAFT:
        return
    session.flush()
    for user_id in set(recipients):
        read_at = None
        if published_at is not None and RNG.random() < read_ratio:
            read_at = published_at + timedelta(hours=RNG.randint(1, 96))
        session.add(
            SqlModelNotificationRecipient(
                notification_id=notification_id,
                user_id=user_id,
                read_at=read_at,
            )
        )


def _seed_notifications(
    session: Session,
    admin_id: UUID,
    academic_affairs_ids: list[UUID],
    lecturers: list[LecturerInfo],
    students: list[StudentInfo],
    classes: dict[tuple[str, int, int, str], ClassInfo],
    enrollments: EnrollmentData,
) -> None:
    student_ids = [student.user_id for student in students]
    lecturer_ids = [lecturer.user_id for lecturer in lecturers]
    all_users = [admin_id, *academic_affairs_ids, *lecturer_ids, *student_ids]
    academic_affairs = academic_affairs_ids[0]

    year_label = f"{CURRENT_START_YEAR}-{CURRENT_START_YEAR + 1}"
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title=f"Kế hoạch tổ chức lễ khai giảng năm học {year_label}",
        content="Nhà trường tổ chức lễ khai giảng vào ngày 05/09. "
        "Sinh viên có mặt trước 7h00 tại hội trường E101, mặc trang phục theo quy định.",
        created_at=_dt(date(CURRENT_START_YEAR, 8, 10)),
        recipients=all_users,
        read_ratio=0.92,
    )
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title=f"Chào mừng năm học mới {year_label}",
        content="Chúc toàn thể giảng viên và sinh viên một năm học nhiều thành công. "
        "Vui lòng theo dõi thông báo thường xuyên để cập nhật lịch học và lịch thi.",
        created_at=_dt(date(CURRENT_START_YEAR, 8, 15)),
        recipients=all_users,
        read_ratio=0.88,
    )
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title="Thông báo nghỉ lễ Quốc khánh 2/9",
        content="Toàn trường nghỉ lễ từ thứ Bảy 31/08 đến hết thứ Ba 02/09. "
        "Các lớp học phần sẽ học bù theo lịch của giảng viên.",
        created_at=_dt(date(CURRENT_START_YEAR, 8, 28)),
        recipients=all_users,
        read_ratio=0.9,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.GENERAL,
        title="Cập nhật thông tin cá nhân trên cổng sinh viên",
        content="Sinh viên kiểm tra và cập nhật số điện thoại, email, địa chỉ trước ngày 30/09. "
        "Thông tin sai lệch có thể ảnh hưởng đến việc liên hệ và xét học bổng.",
        created_at=_dt(date(CURRENT_START_YEAR, 9, 5)),
        recipients=student_ids,
        read_ratio=0.62,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Triển khai đánh giá kết quả rèn luyện học kỳ I",
        content="Lớp trưởng tổng hợp phiếu đánh giá rèn luyện và nộp về Phòng Công tác Sinh viên "
        "trước ngày 15/10. Sinh viên tự đánh giá trên hệ thống trước ngày 10/10.",
        created_at=_dt(date(CURRENT_START_YEAR, 9, 20)),
        recipients=student_ids,
        read_ratio=0.55,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Thông báo lịch kiểm tra giữa kỳ học kỳ I",
        content="Lịch kiểm tra giữa kỳ được cập nhật tại mục Lịch thi. "
        "Sinh viên chủ động liên hệ giảng viên nếu có trùng lịch.",
        created_at=_dt(date(CURRENT_START_YEAR, 10, 15)),
        recipients=student_ids,
        read_ratio=0.76,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Mở đăng ký học phần học kỳ II",
        content="Cổng đăng ký học phần học kỳ II mở từ 25/11 đến 20/12. "
        "Sinh viên đăng ký đủ tín chỉ theo chương trình đào tạo và kiểm tra lịch trùng trước khi xác nhận.",
        created_at=_dt(date(CURRENT_START_YEAR, 11, 25)),
        recipients=student_ids,
        read_ratio=0.42,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Lịch thi kết thúc học phần học kỳ I",
        content="Lịch thi chính thức đã được công bố. Sinh viên mang thẻ sinh viên và giấy tờ tuỳ thân "
        "khi dự thi, có mặt trước giờ thi 15 phút.",
        created_at=_dt(date(CURRENT_START_YEAR, 12, 1)),
        recipients=student_ids,
        read_ratio=0.58,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Thông báo học phí học kỳ II",
        content="Sinh viên hoàn thành học phí học kỳ II trước ngày 31/01. "
        "Sinh viên có hoàn cảnh khó khăn liên hệ Phòng Công tác Sinh viên để được hỗ trợ.",
        created_at=_dt(date(CURRENT_START_YEAR, 12, 5)),
        recipients=student_ids,
        read_ratio=0.36,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Điều chỉnh lịch thi môn Cơ sở dữ liệu",
        content="Buổi thi môn Cơ sở dữ liệu được dời sang ngày 23/12, ca thi và phòng thi không thay đổi. "
        "Sinh viên kiểm tra lại lịch thi cá nhân.",
        created_at=_dt(date(CURRENT_START_YEAR, 12, 8)),
        recipients=student_ids,
        read_ratio=0.44,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Hạn chót đăng ký học phần học kỳ II",
        content="Cổng đăng ký sẽ đóng vào 17h00 ngày 20/12. "
        "Sinh viên chưa đăng ký đủ tín chỉ cần hoàn tất trước thời hạn.",
        created_at=_dt(date(CURRENT_START_YEAR, 12, 10)),
        recipients=student_ids,
        read_ratio=0.48,
    )
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title="Họp hội đồng khoa học tháng 11",
        content="Mời toàn thể giảng viên tham dự họp hội đồng khoa học vào 14h00 thứ Sáu tại phòng B102. "
        "Nội dung: rà soát đề cương học phần và kế hoạch nghiên cứu khoa học.",
        created_at=_dt(date(CURRENT_START_YEAR, 11, 20)),
        recipients=lecturer_ids,
        read_ratio=0.82,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Hướng dẫn nhập điểm giữa kỳ trên hệ thống",
        content="Giảng viên nhập điểm thành phần trước ngày 31/10. "
        "Mọi chỉnh sửa sau thời hạn cần gửi phiếu điều chỉnh về Phòng Đào tạo.",
        created_at=_dt(date(CURRENT_START_YEAR, 10, 5)),
        recipients=lecturer_ids,
        read_ratio=0.72,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Kết quả xét học bổng năm học trước",
        content="Danh sách sinh viên đạt học bổng đã được công bố. "
        "Sinh viên kiểm tra thông tin và phản hồi trước ngày 15/07.",
        created_at=_dt(date(CURRENT_START_YEAR, 6, 30)),
        recipients=student_ids,
        read_ratio=0.95,
    )
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title="Thông báo nghỉ Tết Nguyên đán",
        content="Toàn trường nghỉ Tết từ 26/01 đến hết 02/02. "
        "Các đơn vị bố trí trực theo quy định và bàn giao công việc trước khi nghỉ.",
        created_at=_dt(date(CURRENT_START_YEAR, 1, 20)),
        recipients=all_users,
        status=NotificationStatus.ARCHIVED,
        read_ratio=0.97,
    )
    _add_notification(
        session,
        sender_id=admin_id,
        notification_type=NotificationType.GENERAL,
        title="Dự thảo kế hoạch tuần sinh hoạt công dân đầu khoá",
        content="Dự thảo chương trình tuần sinh hoạt công dân cho sinh viên khoá mới. "
        "Các khoa góp ý trước ngày 30/08.",
        created_at=_dt(date(CURRENT_START_YEAR, 8, 5)),
        recipients=[],
        status=NotificationStatus.DRAFT,
    )
    _add_notification(
        session,
        sender_id=academic_affairs,
        notification_type=NotificationType.ACADEMIC,
        title="Dự thảo lịch thi học kỳ II",
        content="Dự thảo lịch thi học kỳ II đang được lấy ý kiến. "
        "Giảng viên kiểm tra phòng thi và ca thi của học phần mình phụ trách.",
        created_at=_dt(date(CURRENT_START_YEAR, 12, 12)),
        recipients=[],
        status=NotificationStatus.DRAFT,
    )

    current_classes = [
        class_info
        for class_info in classes.values()
        if class_info.semester.is_current
        and len(enrollments.by_class.get(class_info.id, [])) >= 8
    ]
    current_classes.sort(key=lambda item: item.course_key)
    class_messages = (
        (
            "Dời buổi học tuần này",
            (
                "Buổi học tuần này được dời sang thứ Sáu cùng giờ do giảng viên "
                "có lịch công tác. Sinh viên theo dõi lịch trên hệ thống."
            ),
        ),
        (
            "Tài liệu ôn tập cuối kỳ",
            (
                "Tài liệu ôn tập và đề cương chi tiết đã được đăng tải. "
                "Sinh viên đọc trước và chuẩn bị câu hỏi cho buổi ôn tập."
            ),
        ),
        (
            "Nhắc nhở nộp bài tập nhóm",
            (
                "Các nhóm nộp báo cáo bài tập nhóm trước 23h59 Chủ nhật. "
                "Bài nộp muộn sẽ bị trừ điểm theo quy định."
            ),
        ),
        (
            "Thông báo kiểm tra giữa kỳ",
            (
                "Bài kiểm tra giữa kỳ sẽ diễn ra vào tuần sau. "
                "Nội dung bao gồm các chương đã học và bài tập trên lớp."
            ),
        ),
    )
    for class_info, (title, content) in zip(
        current_classes[: len(class_messages)], class_messages, strict=False
    ):
        lecturer_id = class_info.lecturer_id
        _add_notification(
            session,
            sender_id=lecturer_id,
            notification_type=NotificationType.CLASS,
            title=f"{title} - {class_info.course_key.upper()}",
            content=content,
            created_at=NOW - timedelta(days=RNG.randint(1, 12)),
            recipients=enrollments.by_class.get(class_info.id, []),
            course_class_id=class_info.id,
            read_ratio=0.65,
        )

    session.flush()


def _count(session: Session, table: str) -> int:
    value = (
        session.connection()
        .execute(sa.text(f'SELECT count(*) FROM "{table}"'))
        .scalar_one()
    )
    return int(value)


def _print_summary(
    session: Session,
    admin_email: str,
    students: list[StudentInfo],
) -> None:
    print("\n✅ Seed dữ liệu hoàn tất.")
    print(f"   - Năm học: {_count(session, 'academic_year')}")
    print(f"   - Học kỳ: {_count(session, 'semester')}")
    print(
        f"   - Người dùng: {_count(session, 'user')} "
        f"({len(students)} sinh viên, {len(LECTURERS)} giảng viên)"
    )
    print(f"   - Môn học: {_count(session, 'course')}")
    print(f"   - Chương trình đào tạo: {_count(session, 'curriculum')}")
    print(f"   - Lớp học phần: {_count(session, 'course_class')}")
    print(f"   - Buổi học: {_count(session, 'class_session')}")
    print(f"   - Đăng ký học phần: {_count(session, 'enrollment')}")
    print(f"   - Điểm thành phần: {_count(session, 'grade')}")
    print(f"   - Điểm danh: {_count(session, 'attendance')}")
    print(f"   - Thông báo: {_count(session, 'notification')}")
    print(f"\n   Mật khẩu chung cho tài khoản demo: {PASSWORD}")
    print(f"   Quản trị viên: {admin_email} (mật khẩu trong backend/.env)")
    print("   Cán bộ giáo vụ: aa01@husc.edu.vn / aa02@husc.edu.vn")
    print("   Giảng viên mẫu: gv001@husc.edu.vn")
    if students:
        print(f"   Sinh viên mẫu: {students[0].email}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Không hỏi xác nhận trước khi xoá dữ liệu hiện có.",
    )
    args = parser.parse_args()

    if not args.yes:
        if not sys.stdin.isatty():
            print(
                "Từ chối xoá dữ liệu khi không có --yes. "
                "Chạy lại với: python -m scripts.seed_data --yes",
                file=sys.stderr,
            )
            return 1
        print(
            "CẢNH BÁO: script sẽ xoá toàn bộ dữ liệu nghiệp vụ hiện có "
            "trong database và tạo dữ liệu mẫu mới."
        )
        if input("Nhập 'yes' để tiếp tục: ").strip().lower() != "yes":
            print("Đã huỷ.")
            return 1

    config = SeedConfig()
    admin_email = config.admin_email.strip().lower() or "admin@husc.edu.vn"
    engine = create_database_engine(str(app_config.database_url))
    try:
        with Session(engine) as session:
            print("Đang xoá dữ liệu cũ...")
            _delete_all(session)

            print("Đang tạo năm học, học kỳ, môn học và chương trình đào tạo...")
            _, semesters, courses, curriculums = _seed_academic(session)

            print("Đang tạo phòng học và tiết học...")
            room_ids = _seed_rooms_and_periods(session)

            print("Đang tạo tài khoản, giảng viên và sinh viên...")
            admin_id, academic_affairs_ids, lecturers, students = _seed_users(
                session, curriculums, config
            )

            print("Đang lập kế hoạch học tập cho sinh viên...")
            plans = _build_plans(students, semesters, curriculums)

            print("Đang tạo lớp học phần, lịch học, buổi học và lịch thi...")
            classes = _seed_classes(
                session, plans, students, lecturers, courses, semesters, room_ids
            )

            print("Đang tạo đợt đăng ký và đăng ký học phần...")
            enrollments = _seed_registration_and_enrollments(
                session, plans, students, classes
            )

            print("Đang tạo thành phần điểm và điểm...")
            _seed_grading(session, classes, enrollments)

            print("Đang tạo điểm danh...")
            _seed_attendance(session, classes, enrollments)

            print("Đang tạo thông báo và hộp thư...")
            _seed_notifications(
                session,
                admin_id,
                academic_affairs_ids,
                lecturers,
                students,
                classes,
                enrollments,
            )

            session.commit()
            _print_summary(session, admin_email, students)
        return 0
    except Exception as exc:  # noqa: BLE001 - seed script reports and exits
        print(f"Lỗi khi seed dữ liệu: {exc}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
