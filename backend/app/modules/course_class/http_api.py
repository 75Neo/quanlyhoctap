"""Public HTTP schemas of the course_class module reused by other modules' responses.

Only other modules' presentation layers import from here.
"""

from app.modules.course_class.presentation.http.classes.course_class_schemas import (
    CourseClassResponse,
)

__all__ = ["CourseClassResponse"]
