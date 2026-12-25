from unittest.mock import Mock

import pytest

from app.modules.academic.application.commands.curriculums.add_curriculum_course import (
    AddCurriculumCourse,
    AddCurriculumCourseHandler,
)
from app.modules.academic.application.commands.curriculums.create_curriculum import (
    CreateCurriculum,
    CreateCurriculumHandler,
)
from app.modules.academic.application.commands.curriculums.delete_curriculum import (
    DeleteCurriculum,
    DeleteCurriculumHandler,
)
from app.modules.academic.application.commands.curriculums.remove_curriculum_course import (
    RemoveCurriculumCourse,
    RemoveCurriculumCourseHandler,
)
from app.modules.academic.application.commands.curriculums.update_curriculum import (
    UpdateCurriculum,
    UpdateCurriculumHandler,
)
from app.modules.academic.application.commands.curriculums.update_curriculum_course import (
    UpdateCurriculumCourse,
    UpdateCurriculumCourseHandler,
)
from app.modules.academic.application.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumNotFound,
)
from app.modules.academic.application.queries.curriculums.get_curriculum import (
    GetCurriculum,
    GetCurriculumHandler,
)
from app.modules.academic.application.queries.curriculums.list_curriculum_courses import (
    ListCurriculumCourses,
    ListCurriculumCoursesHandler,
)
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.domain.types import CourseStatus, CurriculumStatus
from tests.factories import (
    COURSE_ID,
    CURRICULUM_ID,
    OTHER_COURSE_ID,
    make_course,
    make_curriculum,
    make_link,
)
from tests.helpers import expect_conflict, expect_err, expect_ok


@pytest.fixture
def curriculums() -> Mock:
    repo = Mock(spec=CurriculumRepository)
    repo.get_by_id.return_value = make_curriculum()
    repo.get_by_code.return_value = None
    repo.list_courses.return_value = []
    repo.get_course.return_value = None
    repo.add.side_effect = lambda value: value
    repo.update.side_effect = lambda value: value
    repo.add_course.side_effect = lambda link, curriculum: link
    repo.update_course.side_effect = lambda link, curriculum: link
    repo.list_page.return_value = [make_curriculum()]
    repo.count.return_value = 1
    return repo


@pytest.fixture
def courses() -> Mock:
    repo = Mock(spec=CourseRepository)
    repo.get_by_id.return_value = make_course()
    return repo


@pytest.fixture
def students() -> Mock:
    # This use case only depends on the public reader operation.
    repo = Mock()
    repo.has_students_in_curriculum.return_value = False
    return repo


def _link_request(
    course_id: str = COURSE_ID,
    recommended_semester: int = 1,
) -> AddCurriculumCourse:
    return AddCurriculumCourse(
        CURRICULUM_ID, course_id, recommended_semester, True, "CORE"
    )


def _update_link_request(
    course_id: str = COURSE_ID,
    recommended_semester: int = 1,
) -> UpdateCurriculumCourse:
    return UpdateCurriculumCourse(
        CURRICULUM_ID, course_id, recommended_semester, True, "CORE"
    )


def test_create_curriculum_saves_valid_draft(curriculums: Mock) -> None:
    created = expect_ok(
        CreateCurriculumHandler(curriculums).handle(
            CreateCurriculum("CS26", "Computer Science")
        )
    )
    assert created.status is CurriculumStatus.DRAFT
    assert created.total_credits == 0 and created.version_no == 1
    curriculums.add.assert_called_once_with(created)


def test_create_curriculum_rejects_existing_code(curriculums: Mock) -> None:
    curriculums.get_by_code.return_value = make_curriculum()
    assert (
        expect_err(
            CreateCurriculumHandler(curriculums).handle(
                CreateCurriculum("CS26", "Computer Science")
            )
        )
        == CurriculumCodeAlreadyExists()
    )
    curriculums.add.assert_not_called()


def test_create_curriculum_rejects_invalid_name(curriculums: Mock) -> None:
    error = expect_conflict(
        CreateCurriculumHandler(curriculums).handle(CreateCurriculum("CS26", " "))
    )
    assert "name" in error.message
    curriculums.add.assert_not_called()


def test_create_curriculum_maps_storage_conflict(curriculums: Mock) -> None:
    curriculums.add.side_effect = CurriculumStorageConflict()
    assert (
        expect_err(
            CreateCurriculumHandler(curriculums).handle(
                CreateCurriculum("CS26", "Computer Science")
            )
        )
        == CurriculumCodeAlreadyExists()
    )


def test_get_curriculum_returns_not_found(curriculums: Mock) -> None:
    curriculums.get_by_id.return_value = None
    assert expect_err(
        GetCurriculumHandler(curriculums).handle(GetCurriculum(CURRICULUM_ID))
    ) == (CurriculumNotFound())


def test_update_curriculum_rejects_skipped_status(
    curriculums: Mock, courses: Mock
) -> None:
    error = expect_conflict(
        UpdateCurriculumHandler(curriculums, courses).handle(
            UpdateCurriculum(CURRICULUM_ID, status=CurriculumStatus.ARCHIVED)
        )
    )
    assert "transition" in error.message
    curriculums.update.assert_not_called()


def test_update_curriculum_rejects_activation_without_courses(
    curriculums: Mock, courses: Mock
) -> None:
    error = expect_conflict(
        UpdateCurriculumHandler(curriculums, courses).handle(
            UpdateCurriculum(CURRICULUM_ID, status=CurriculumStatus.ACTIVE)
        )
    )
    assert "empty" in error.message
    curriculums.update.assert_not_called()


@pytest.mark.parametrize("missing", [True, False])
def test_activation_rejects_missing_or_inactive_course(
    curriculums: Mock, courses: Mock, missing: bool
) -> None:
    curriculums.list_courses.return_value = [make_link()]
    courses.get_by_id.return_value = (
        None if missing else make_course(status=CourseStatus.INACTIVE)
    )
    error = expect_conflict(
        UpdateCurriculumHandler(curriculums, courses).handle(
            UpdateCurriculum(CURRICULUM_ID, status=CurriculumStatus.ACTIVE)
        )
    )
    assert "active and available" in error.message
    curriculums.update.assert_not_called()


def test_update_curriculum_activates_using_current_course_credits(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.list_courses.return_value = [make_link()]
    courses.get_by_id.return_value = make_course(credits=5)
    updated = expect_ok(
        UpdateCurriculumHandler(curriculums, courses).handle(
            UpdateCurriculum(CURRICULUM_ID, status=CurriculumStatus.ACTIVE)
        )
    )
    assert updated.status is CurriculumStatus.ACTIVE
    assert updated.total_credits == 5
    assert updated.version_no == 2
    curriculums.update.assert_called_once_with(updated)


def test_update_curriculum_rejects_duplicate_new_code(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.get_by_code.return_value = make_curriculum()
    assert (
        expect_err(
            UpdateCurriculumHandler(curriculums, courses).handle(
                UpdateCurriculum(CURRICULUM_ID, code="CS27")
            )
        )
        == CurriculumCodeAlreadyExists()
    )
    curriculums.update.assert_not_called()


def test_update_curriculum_maps_storage_conflict(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.update.side_effect = CurriculumStorageConflict()
    error = expect_conflict(
        UpdateCurriculumHandler(curriculums, courses).handle(
            UpdateCurriculum(CURRICULUM_ID, name="New name")
        )
    )
    assert "conflicts" in error.message


@pytest.mark.parametrize("reason", ["status", "students", "links"])
def test_delete_curriculum_checks_references(
    curriculums: Mock, students: Mock, reason: str
) -> None:
    if reason == "status":
        curriculums.get_by_id.return_value = make_curriculum(
            status=CurriculumStatus.ACTIVE
        )
    elif reason == "students":
        students.has_students_in_curriculum.return_value = True
    else:
        curriculums.list_courses.return_value = [make_link()]

    assert isinstance(
        expect_err(
            DeleteCurriculumHandler(curriculums, students).handle(
                DeleteCurriculum(CURRICULUM_ID)
            )
        ),
        CurriculumConflict,
    )
    curriculums.remove.assert_not_called()


def test_delete_curriculum_succeeds(curriculums: Mock, students: Mock) -> None:
    assert (
        expect_ok(
            DeleteCurriculumHandler(curriculums, students).handle(
                DeleteCurriculum(CURRICULUM_ID)
            )
        )
        is None
    )
    curriculums.remove.assert_called_once_with(curriculums.get_by_id.return_value)


def test_delete_curriculum_maps_storage_conflict(
    curriculums: Mock, students: Mock
) -> None:
    curriculums.remove.side_effect = CurriculumStorageConflict()
    assert (
        "referenced"
        in expect_conflict(
            DeleteCurriculumHandler(curriculums, students).handle(
                DeleteCurriculum(CURRICULUM_ID)
            )
        ).message
    )


def test_add_curriculum_course_requires_draft(curriculums: Mock, courses: Mock) -> None:
    curriculums.get_by_id.return_value = make_curriculum(status=CurriculumStatus.ACTIVE)
    assert (
        "draft"
        in expect_conflict(
            AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
        ).message
    )
    curriculums.add_course.assert_not_called()


def test_add_curriculum_course_rejects_missing_course(
    curriculums: Mock, courses: Mock
) -> None:
    courses.get_by_id.return_value = None
    assert expect_err(
        AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
    ) == CurriculumNotFound("Course")


def test_add_curriculum_course_rejects_inactive_course(
    curriculums: Mock, courses: Mock
) -> None:
    courses.get_by_id.return_value = make_course(status=CourseStatus.INACTIVE)
    assert (
        "active"
        in expect_conflict(
            AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
        ).message
    )


def test_add_curriculum_course_rejects_duplicate(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.list_courses.return_value = [make_link()]
    assert (
        "already belongs"
        in expect_conflict(
            AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
        ).message
    )
    curriculums.add_course.assert_not_called()


def test_add_curriculum_course_rejects_invalid_link(
    curriculums: Mock, courses: Mock
) -> None:
    assert (
        "positive"
        in expect_conflict(
            AddCurriculumCourseHandler(curriculums, courses).handle(
                _link_request(recommended_semester=0)
            )
        ).message
    )
    curriculums.add_course.assert_not_called()


def test_add_curriculum_course_rejects_total_credit_overflow(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.list_courses.return_value = [make_link(course_id=OTHER_COURSE_ID)]
    courses.get_by_id.return_value = make_course(credits=32767)
    error = expect_conflict(
        AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
    )
    assert "credits exceed" in error.message
    curriculums.add_course.assert_not_called()


def test_add_curriculum_course_recalculates_and_persists(
    curriculums: Mock, courses: Mock
) -> None:
    added = expect_ok(
        AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
    )
    link, revised = curriculums.add_course.call_args.args
    assert link == added
    assert (revised.total_credits, revised.version_no) == (3, 2)


def test_add_curriculum_course_maps_storage_conflict(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.add_course.side_effect = CurriculumStorageConflict("duplicate")
    assert (
        "duplicate"
        in expect_conflict(
            AddCurriculumCourseHandler(curriculums, courses).handle(_link_request())
        ).message
    )


def test_update_curriculum_course_requires_existing_link(
    curriculums: Mock, courses: Mock
) -> None:
    assert expect_err(
        UpdateCurriculumCourseHandler(curriculums, courses).handle(
            _update_link_request()
        )
    ) == CurriculumNotFound("Curriculum course")


def test_update_curriculum_course_rejects_invalid_link(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.get_course.return_value = make_link()
    assert (
        "positive"
        in expect_conflict(
            UpdateCurriculumCourseHandler(curriculums, courses).handle(
                _update_link_request(recommended_semester=0)
            )
        ).message
    )
    curriculums.update_course.assert_not_called()


def test_update_curriculum_course_saves_valid_link(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.get_course.return_value = make_link()
    curriculums.list_courses.return_value = [make_link()]
    updated = expect_ok(
        UpdateCurriculumCourseHandler(curriculums, courses).handle(
            _update_link_request(recommended_semester=3)
        )
    )
    assert updated.recommended_semester == 3
    link, revised = curriculums.update_course.call_args.args
    assert link == updated and revised.total_credits == 3


def test_remove_curriculum_course_recalculates_remaining_credits(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.get_by_id.return_value = make_curriculum(total_credits=6)
    curriculums.get_course.return_value = make_link()
    curriculums.list_courses.return_value = [
        make_link(),
        make_link(course_id=OTHER_COURSE_ID),
    ]
    assert (
        expect_ok(
            RemoveCurriculumCourseHandler(curriculums, courses).handle(
                RemoveCurriculumCourse(CURRICULUM_ID, COURSE_ID)
            )
        )
        is None
    )
    link, revised = curriculums.remove_course.call_args.args
    assert link.course_id == COURSE_ID
    assert (revised.total_credits, revised.version_no) == (3, 2)


def test_remove_curriculum_course_rejects_missing_link(
    curriculums: Mock, courses: Mock
) -> None:
    assert expect_err(
        RemoveCurriculumCourseHandler(curriculums, courses).handle(
            RemoveCurriculumCourse(CURRICULUM_ID, COURSE_ID)
        )
    ) == CurriculumNotFound("Curriculum course")
    curriculums.remove_course.assert_not_called()


def test_remove_curriculum_course_maps_storage_conflict(
    curriculums: Mock, courses: Mock
) -> None:
    curriculums.get_course.return_value = make_link()
    curriculums.list_courses.return_value = [make_link()]
    curriculums.remove_course.side_effect = CurriculumStorageConflict("locked")
    assert (
        "locked"
        in expect_conflict(
            RemoveCurriculumCourseHandler(curriculums, courses).handle(
                RemoveCurriculumCourse(CURRICULUM_ID, COURSE_ID)
            )
        ).message
    )


def test_list_curriculum_courses_requires_curriculum(curriculums: Mock) -> None:
    curriculums.get_by_id.return_value = None
    assert (
        expect_err(
            ListCurriculumCoursesHandler(curriculums).handle(
                ListCurriculumCourses(CURRICULUM_ID)
            )
        )
        == CurriculumNotFound()
    )
