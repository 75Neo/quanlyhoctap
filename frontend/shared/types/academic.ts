import type { components } from "#shared/types/api";
import type { StatusMap } from "#shared/types/status";

type Schemas = components["schemas"];

export type AcademicYear = Schemas["AcademicYearResponse"];
export type AcademicYearStatus = Schemas["AcademicYearStatus"];
export type Semester = Schemas["SemesterResponse"];
export type SemesterStatus = Schemas["SemesterStatus"];
export type Course = Schemas["CourseResponse"];
export type CourseStatus = Schemas["CourseStatus"];
export type CoursePrerequisite = Schemas["CoursePrerequisiteResponse"];
export type Curriculum = Schemas["CurriculumResponse"];
export type CurriculumStatus = Schemas["CurriculumStatus"];
export type CurriculumCourse = Schemas["CurriculumCourseResponse"];

export const ACADEMIC_YEAR_STATUS: StatusMap<AcademicYearStatus> = {
  PLANNED: { label: "Dự kiến", tone: "info" },
  ACTIVE: { label: "Đang diễn ra", tone: "success" },
  CLOSED: { label: "Đã kết thúc", tone: "neutral" },
};

export const SEMESTER_STATUS: StatusMap<SemesterStatus> = ACADEMIC_YEAR_STATUS;

export const COURSE_STATUS: StatusMap<CourseStatus> = {
  ACTIVE: { label: "Đang áp dụng", tone: "success" },
  INACTIVE: { label: "Ngừng áp dụng", tone: "neutral" },
};

export const CURRICULUM_STATUS: StatusMap<CurriculumStatus> = {
  DRAFT: { label: "Bản nháp", tone: "info" },
  ACTIVE: { label: "Đang áp dụng", tone: "success" },
  ARCHIVED: { label: "Lưu trữ", tone: "neutral" },
};
