import csv
from datetime import date
from io import StringIO
from types import SimpleNamespace
from typing import cast
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import HTTPException, Response

from app.modules.auth.domain.entities.user import User
from app.modules.auth.domain.types import Role
from app.modules.course_class.domain.types import ClassSessionStatus
from app.modules.student_portal.infrastructure.read_models import (
    SqlModelStudentPortalReader,
)
from app.modules.student_portal.module import student_portal_queries
from app.modules.student_portal.presentation.http.portal import router as portal_http


def test_recurring_schedule_uses_iso_weekdays():
    class_id, schedule_id, room_id = uuid4(), uuid4(), uuid4()
    session = Mock()
    results = [
        [SimpleNamespace(id=class_id, class_code="CS01")],
        [],
        [
            SimpleNamespace(
                id=schedule_id,
                course_class_id=class_id,
                room_id=room_id,
                start_date=date(2026, 10, 19),
                end_date=date(2026, 10, 25),
                day_of_week=1,
                start_period_no=1,
                end_period_no=3,
            )
        ],
    ]
    session.exec.side_effect = [Mock(all=Mock(return_value=items)) for items in results]
    query = SqlModelStudentPortalReader(session)
    query.class_ids = Mock(return_value=[class_id])
    events = query.events(
        str(uuid4()), False, date(2026, 10, 19), date(2026, 10, 25), False
    )
    assert [(item["date"], item["kind"]) for item in events] == [
        (date(2026, 10, 19), "RECURRING")
    ]


def test_cancelled_session_overrides_recurring_slot():
    class_id, schedule_id, room_id, lecturer_id = uuid4(), uuid4(), uuid4(), uuid4()
    day = date(2026, 10, 19)
    session = Mock()
    results = [
        [SimpleNamespace(id=class_id, class_code="CS01")],
        [
            SimpleNamespace(
                id=uuid4(),
                course_class_id=class_id,
                class_schedule_id=schedule_id,
                lecturer_id=lecturer_id,
                room_id=room_id,
                session_date=day,
                start_period_no=1,
                end_period_no=3,
                status=ClassSessionStatus.CANCELLED,
                topic="Cancelled",
            )
        ],
        [
            SimpleNamespace(
                id=schedule_id,
                course_class_id=class_id,
                room_id=room_id,
                start_date=day,
                end_date=day,
                day_of_week=1,
                start_period_no=1,
                end_period_no=3,
            )
        ],
    ]
    session.exec.side_effect = [Mock(all=Mock(return_value=items)) for items in results]
    query = SqlModelStudentPortalReader(session)
    query.class_ids = Mock(return_value=[class_id])
    events = query.events(str(lecturer_id), True, day, day, False)
    assert len(events) == 1
    assert events[0]["kind"] == "SESSION"
    assert events[0]["status"] == "CANCELLED"


def test_student_without_eligible_classes_has_no_events():
    session = Mock()
    query = SqlModelStudentPortalReader(session)
    query.class_ids = Mock(return_value=[])
    assert (
        query.events(str(uuid4()), False, date(2026, 10, 19), date(2026, 10, 25), False)
        == []
    )
    session.exec.assert_not_called()


def test_unassigned_lecturer_cannot_export_roster():
    session = Mock()
    session.get.side_effect = [object(), None]
    with pytest.raises(PermissionError):
        SqlModelStudentPortalReader(session).roster(uuid4(), str(uuid4()), False)
    session.exec.assert_not_called()


def test_date_window_limits_to_ninety_days():
    start = date(2026, 10, 1)
    assert portal_http._date_window(start, date(2026, 12, 30)) == (
        start,
        date(2026, 12, 30),
    )
    for end in (date(2026, 9, 30), date(2026, 12, 31)):
        with pytest.raises(HTTPException) as error:
            portal_http._date_window(start, end)
        assert error.value.status_code == 422


def test_roster_export_utf8_bom_and_csv_formula_escaping():
    query = Mock()
    query.roster.return_value = [
        {
            "student_code": "=2+2",
            "full_name": "Nguyễn, An",
            "email": "\t@danger",
            "status": "REGISTERED",
        }
    ]
    user = cast(User, SimpleNamespace(id=str(uuid4()), role=Role.LECTURER))
    class_id = uuid4()
    response = portal_http.export_class_roster(
        class_id, user, student_portal_queries(query)
    )
    body = bytes(response.body)
    assert body.startswith(b"\xef\xbb\xbf")
    records = list(csv.reader(StringIO(body.decode("utf-8-sig"))))
    assert records[0] == ["STT", "MSSV", "Họ tên", "Email", "Trạng thái đăng ký"]
    assert records[1] == ["1", "'=2+2", "Nguyễn, An", "'\t@danger", "REGISTERED"]
    query.roster.assert_called_once_with(class_id, user.id, False)
    assert response.headers["cache-control"] == "no-store"


def test_class_roster_json_returns_typed_students_without_caching():
    query = Mock()
    query.roster.return_value = [
        {
            "enrollment_id": str(uuid4()),
            "student_id": str(uuid4()),
            "student_code": "SV001",
            "full_name": "An Nguyen",
            "email": "an@example.com",
            "status": "REGISTERED",
        }
    ]
    user = cast(User, SimpleNamespace(id=str(uuid4()), role=Role.LECTURER))
    class_id = uuid4()
    response = Response()
    rows = portal_http.get_class_roster(
        class_id, user, student_portal_queries(query), response
    )
    assert [row.student_code for row in rows] == ["SV001"]
    assert response.headers["cache-control"] == "no-store"
    query.roster.assert_called_once_with(class_id, user.id, False)


def test_class_roster_json_rejects_unassigned_lecturer():
    query = Mock()
    query.roster.side_effect = PermissionError("Lecturer is not assigned")
    user = cast(User, SimpleNamespace(id=str(uuid4()), role=Role.LECTURER))
    with pytest.raises(HTTPException) as error:
        portal_http.get_class_roster(
            uuid4(), user, student_portal_queries(query), Response()
        )
    assert error.value.status_code == 403
