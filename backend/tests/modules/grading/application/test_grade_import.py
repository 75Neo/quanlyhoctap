import json
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.grading.application.grade_import import (
    GradeImportInvalid,
    normalize_grade_rows,
)
from app.modules.grading.infrastructure.adapters import grade_import as import_adapter
from app.modules.grading.infrastructure.adapters.grade_import import (
    SqlModelGradeImportGateway,
)


def row(score: object, student: str = "S01", component: str = "C01") -> dict:
    return {"student_code": student, "component_code": component, "score": score}


@pytest.mark.parametrize("score", ["0", "10", "9.75", 7, " 5.5 "])
def test_valid_grade_values(score):
    result = normalize_grade_rows([row(score)])
    assert float(result[0]["score"]) == float(score)


@pytest.mark.parametrize("score", ["-0.1", "10.01", "7.123", "NaN", "Infinity", "abc"])
def test_invalid_grade_values(score):
    with pytest.raises(GradeImportInvalid, match="Grade import validation failed"):
        normalize_grade_rows([row(score)])


def test_duplicate_student_component_pair_rejected():
    with pytest.raises(GradeImportInvalid) as error:
        normalize_grade_rows([row(6), row(7)])
    assert error.value.errors[0]["row"] == 3


def test_blank_scores_and_empty_rows_ignored():
    assert [
        r["student_code"]
        for r in normalize_grade_rows([row(""), row(None, "", ""), row(8, "S02")])
    ] == ["S02"]


def test_import_requires_at_least_one_score():
    with pytest.raises(GradeImportInvalid):
        normalize_grade_rows([row(None)])


def test_import_limits_data_rows():
    with pytest.raises(GradeImportInvalid) as error:
        normalize_grade_rows([row(6)] * 5001)
    assert "Maximum 5000" in error.value.errors[0]["detail"]


def test_missing_student_code_is_rejected():
    with pytest.raises(GradeImportInvalid) as error:
        normalize_grade_rows([row(7, student="")])
    assert "required" in error.value.errors[0]["detail"]


@pytest.fixture
def gateway():
    session, redis = Mock(), Mock()
    result = SqlModelGradeImportGateway(session, redis)
    result._access = Mock()
    result._validate = Mock(
        return_value=[
            {
                "enrollment_id": str(uuid4()),
                "component_id": str(uuid4()),
                "score": "8.5",
            }
        ]
    )
    return result


def confirmation(gateway, actor_id: str, class_id: str) -> str:
    token = "t" * 43
    raw = json.dumps(
        {
            "actor_id": actor_id,
            "class_id": class_id,
            "rows": [row("8.5")],
        }
    )
    gateway.redis.get.return_value = raw
    gateway.redis.getdel.return_value = raw
    return token


def test_preview_rejects_xlsx_with_missing_headers(gateway, monkeypatch):
    sheet = Mock(total_height=1, selected_columns=[SimpleNamespace(name="score")])
    reader = Mock()
    reader.load_sheet.return_value = sheet
    monkeypatch.setattr(
        import_adapter.fastexcel, "read_excel", Mock(return_value=reader)
    )
    with pytest.raises(GradeImportInvalid) as error:
        gateway.preview(uuid4(), str(uuid4()), b"xlsx-file")
    assert "Expected headers" in error.value.errors[0]["detail"]
    gateway.redis.set.assert_not_called()


def test_preview_creates_single_use_token_for_valid_rows(gateway, monkeypatch):
    sheet = Mock(
        total_height=1,
        selected_columns=[
            SimpleNamespace(name=name)
            for name in ("student_code", "component_code", "score")
        ],
    )
    sheet.to_arrow.return_value.to_pylist.return_value = [row("7.5")]
    reader = Mock()
    reader.load_sheet.return_value = sheet
    monkeypatch.setattr(
        import_adapter.fastexcel, "read_excel", Mock(return_value=reader)
    )
    class_id, actor = uuid4(), str(uuid4())
    response = gateway.preview(class_id, actor, b"xlsx-file")
    assert response["valid_rows"] == 1
    key, payload = gateway.redis.set.call_args.args
    assert key.endswith(response["confirm_token"])
    assert json.loads(payload)["actor_id"] == actor
    assert gateway.redis.set.call_args.kwargs["ex"] == 900


def test_token_for_another_actor_remains_unused(gateway):
    class_id, actor = uuid4(), str(uuid4())
    token = confirmation(gateway, actor, str(class_id))
    with pytest.raises(PermissionError):
        gateway.confirm(class_id, str(uuid4()), token)
    gateway.redis.getdel.assert_not_called()
    gateway.session.commit.assert_not_called()


def test_confirm_imports_once(gateway):
    class_id, actor = uuid4(), str(uuid4())
    token = confirmation(gateway, actor, str(class_id))
    assert gateway.confirm(class_id, actor, token) == {"imported_rows": 1}
    gateway.session.commit.assert_called_once()
    gateway.redis.get.return_value = None
    with pytest.raises(GradeImportInvalid):
        gateway.confirm(class_id, actor, token)
    gateway.session.commit.assert_called_once()


def test_import_rolls_back_when_commit_fails(gateway):
    class_id, actor = uuid4(), str(uuid4())
    token = confirmation(gateway, actor, str(class_id))
    gateway.session.commit.side_effect = RuntimeError("database error")
    with pytest.raises(RuntimeError, match="database error"):
        gateway.confirm(class_id, actor, token)
    gateway.session.rollback.assert_called_once()


@pytest.mark.parametrize(
    "status,grading",
    [
        (CourseClassStatus.CANCELLED, GradingStatus.DRAFT),
        (CourseClassStatus.OPEN, GradingStatus.FINALIZED),
    ],
)
def test_cannot_import_cancelled_or_finalized_class(status, grading):
    class_id, actor = uuid4(), str(uuid4())
    session = Mock()
    session.get.side_effect = lambda model, *_args, **_kwargs: (
        SimpleNamespace(status=status, grading_status=grading)
        if model is SqlModelCourseClass
        else object()
    )
    with pytest.raises(GradeImportInvalid):
        SqlModelGradeImportGateway(session, Mock())._access(class_id, actor)


def test_only_assigned_lecturer_can_import():
    class_id, actor = uuid4(), str(uuid4())
    session = Mock()
    session.get.side_effect = lambda model, *_args, **_kwargs: (
        SimpleNamespace(
            status=CourseClassStatus.OPEN, grading_status=GradingStatus.DRAFT
        )
        if model is SqlModelCourseClass
        else None
    )
    with pytest.raises(PermissionError):
        SqlModelGradeImportGateway(session, Mock())._access(class_id, actor)
