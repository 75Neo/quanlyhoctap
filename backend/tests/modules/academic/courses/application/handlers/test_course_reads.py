"""Read paths for courses and their prerequisites."""

from unittest.mock import Mock

import pytest

from app.modules.academic.application.errors import CourseNotFound
from app.modules.academic.application.queries.courses.get_course import (
    GetCourse,
    GetCourseHandler,
)
from app.modules.academic.application.queries.courses.list_course_prerequisites import (
    ListCoursePrerequisites,
    ListCoursePrerequisitesHandler,
)
from app.modules.academic.application.queries.courses.list_courses import (
    ListCourses,
    ListCoursesHandler,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import CourseRepository
from app.modules.academic.domain.types import CourseStatus
from app.shared.pagination import Page
from tests.factories import COURSE_ID, OTHER_COURSE_ID, make_course
from tests.helpers import expect_err, expect_ok


@pytest.mark.parametrize("exists", [False, True])
def test_get_course_returns_result(exists: bool) -> None:
    repo = Mock(spec=CourseRepository)
    expected = make_course() if exists else None
    repo.get_by_id.return_value = expected

    result = GetCourseHandler(repo).handle(GetCourse(COURSE_ID))

    if exists:
        assert expect_ok(result) == expected
    else:
        assert expect_err(result) == CourseNotFound()
    repo.get_by_id.assert_called_once_with(COURSE_ID)


@pytest.mark.parametrize("status", [None, CourseStatus.INACTIVE])
def test_list_courses_applies_status_and_pagination(
    status: CourseStatus | None,
) -> None:
    repo = Mock(spec=CourseRepository)
    repo.list_page.return_value = [make_course()]
    repo.count.return_value = 1

    assert ListCoursesHandler(repo).handle(ListCourses(4, 10, status)) == Page(
        items=[make_course()], total=1
    )
    repo.list_page.assert_called_once_with(4, 10, status.value if status else None)
    repo.count.assert_called_once_with(status.value if status else None)


@pytest.mark.parametrize("exists", [False, True])
def test_list_prerequisites_requires_existing_course(exists: bool) -> None:
    repo = Mock(spec=CourseRepository)
    repo.get_by_id.return_value = make_course() if exists else None
    links = [CoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")]
    repo.list_prerequisites.return_value = links

    result = ListCoursePrerequisitesHandler(repo).handle(
        ListCoursePrerequisites(COURSE_ID)
    )

    if exists:
        assert expect_ok(result) == links
        repo.list_prerequisites.assert_called_once_with(COURSE_ID)
    else:
        assert expect_err(result) == CourseNotFound()
        repo.list_prerequisites.assert_not_called()
