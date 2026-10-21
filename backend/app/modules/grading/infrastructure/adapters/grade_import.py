"""Excel grade import with Redis one-time confirmation and atomic database writes."""

import json
import secrets
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import fastexcel
from redis import Redis
from redis.exceptions import RedisError
from sqlmodel import Session, col, select

from app.modules.auth.infrastructure.persistence.models.sqlmodel_student import (
    SqlModelStudent,
)
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.grading.application.grade_import import (
    GradeImportInvalid,
    GradeImportUnavailable,
    normalize_grade_rows,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)

TOKEN_PREFIX = "grading:import:"
TOKEN_TTL = 900


class GradeImportGateway:
    def __init__(self, session: Session, redis: Redis):
        self.session = session
        self.redis = redis

    def _access(self, class_id: UUID, actor_id: str, lock: bool = False) -> None:
        course = self.session.get(SqlModelCourseClass, class_id, with_for_update=lock)
        if course is None:
            raise LookupError("Course class not found")
        if (
            self.session.get(SqlModelTeachingAssignment, (class_id, UUID(actor_id)))
            is None
        ):
            raise PermissionError("Lecturer is not assigned to this class")
        if (
            course.grading_status == GradingStatus.FINALIZED
            or course.status == CourseClassStatus.CANCELLED
        ):
            raise GradeImportInvalid(
                [{"row": 0, "detail": "Class is cancelled or grades are finalized"}]
            )

    def _mapping(self, class_id: UUID) -> tuple[dict[str, UUID], set[str]]:
        enrollments = self.session.exec(
            select(SqlModelEnrollment, SqlModelStudent)
            .join(
                SqlModelStudent,
                col(SqlModelEnrollment.student_id) == col(SqlModelStudent.user_id),
            )
            .where(
                SqlModelEnrollment.course_class_id == class_id,
                col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
            )
        ).all()
        students = {
            student.student_code: enrollment.id for enrollment, student in enrollments
        }
        components = {
            str(row)
            for row in self.session.exec(
                select(SqlModelGradeComponent.id).where(
                    SqlModelGradeComponent.course_class_id == class_id
                )
            ).all()
        }
        return students, components

    def _validate(self, class_id: UUID, rows: list[dict]) -> list[dict]:
        students, components = self._mapping(class_id)
        errors = []
        prepared = []
        for row in rows:
            if row["student_code"] not in students:
                errors.append(
                    {"row": row["row"], "detail": "Student not registered in class"}
                )
            elif row["component_code"] not in components:
                errors.append(
                    {"row": row["row"], "detail": "Grade component not in class"}
                )
            else:
                prepared.append(
                    {
                        "enrollment_id": str(students[row["student_code"]]),
                        "component_id": row["component_code"],
                        "score": row["score"],
                    }
                )
        if errors:
            raise GradeImportInvalid(errors[:100])
        return prepared

    def template(self, class_id: UUID, actor_id: str) -> list[dict]:
        self._access(class_id, actor_id)
        students, components = self._mapping(class_id)
        return [
            {"student_code": s, "component_code": c, "score": ""}
            for s in sorted(students)
            for c in sorted(components)
        ]

    def preview(self, class_id: UUID, actor_id: str, contents: bytes) -> dict:
        self._access(class_id, actor_id)
        if len(contents) > 5 * 1024 * 1024:
            raise GradeImportInvalid(
                [{"row": 0, "detail": "Maximum file size is 5 MB"}]
            )
        try:
            reader = fastexcel.read_excel(contents)
            sheet = reader.load_sheet(0, n_rows=5002)
            if sheet.total_height > 5000:
                raise GradeImportInvalid(
                    [{"row": 0, "detail": "Maximum 5000 data rows"}]
                )
            if not {"student_code", "component_code", "score"}.issubset(
                {column.name for column in sheet.selected_columns}
            ):
                raise GradeImportInvalid(
                    [
                        {
                            "row": 1,
                            "detail": "Expected headers: student_code, component_code, score",
                        }
                    ]
                )
            rows = sheet.to_arrow().to_pylist()
        except GradeImportInvalid:
            raise
        except (
            fastexcel.FastExcelError,
            ValueError,
            TypeError,
            RuntimeError,
            OSError,
        ) as error:
            raise GradeImportInvalid(
                [{"row": 0, "detail": "Cannot read .xlsx worksheet"}]
            ) from error
        normalized = normalize_grade_rows(rows)
        self._validate(class_id, normalized)
        token = secrets.token_urlsafe(32)
        data = {"actor_id": actor_id, "class_id": str(class_id), "rows": normalized}
        try:
            self.redis.set(TOKEN_PREFIX + token, json.dumps(data), ex=TOKEN_TTL)
        except RedisError as error:
            raise GradeImportUnavailable(
                "Grade import confirmation store unavailable"
            ) from error
        return {
            "confirm_token": token,
            "expires_in_seconds": TOKEN_TTL,
            "valid_rows": len(normalized),
            "errors": [],
        }

    def confirm(self, class_id: UUID, actor_id: str, token: str) -> dict:
        if len(token) != 43 or not all(c.isalnum() or c in "-_" for c in token):
            raise GradeImportInvalid(
                [{"row": 0, "detail": "Invalid or expired confirmation token"}]
            )
        try:
            raw = self.redis.get(TOKEN_PREFIX + token)
        except RedisError as error:
            raise GradeImportUnavailable(
                "Grade import confirmation store unavailable"
            ) from error
        if not raw:
            raise GradeImportInvalid(
                [{"row": 0, "detail": "Invalid or expired confirmation token"}]
            )
        payload = json.loads(raw)
        if payload["actor_id"] != actor_id or payload["class_id"] != str(class_id):
            raise PermissionError("Confirmation token belongs to another request")
        try:
            # Validate ownership before consuming the one-time token. GETDEL
            # ensures that only one concurrent confirmation can commit.
            if self.redis.getdel(TOKEN_PREFIX + token) is None:
                raise GradeImportInvalid(
                    [{"row": 0, "detail": "Invalid or expired confirmation token"}]
                )
        except RedisError as error:
            raise GradeImportUnavailable(
                "Grade import confirmation store unavailable"
            ) from error
        try:
            self._access(class_id, actor_id, lock=True)
            normalized = normalize_grade_rows(payload["rows"])
            prepared = self._validate(class_id, normalized)
            now = datetime.now(UTC)
            for item in prepared:
                enrollment_id = UUID(item["enrollment_id"])
                component_id = UUID(item["component_id"])
                existing = self.session.get(
                    SqlModelGrade, (enrollment_id, component_id)
                )
                if existing is None:
                    self.session.add(
                        SqlModelGrade(
                            enrollment_id=enrollment_id,
                            grade_component_id=component_id,
                            score=Decimal(item["score"]),
                            updated_by=UUID(actor_id),
                            updated_at=now,
                        )
                    )
                else:
                    existing.score = Decimal(item["score"])
                    existing.updated_by = UUID(actor_id)
                    existing.updated_at = now
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise
        return {"imported_rows": len(prepared)}
