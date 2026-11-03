import type { components } from "#shared/types/api";

type Schemas = components["schemas"];

export type GradeComponent = Schemas["GradeComponentResponse"];
export type Grade = Schemas["GradeResponse"];
export type PublishedResult = Schemas["PublishedResult"];
export type AcademicSummary = Schemas["AcademicSummary"];
export type LearningProgress = Schemas["LearningProgress"];
export type CurriculumCourseProgress = Schemas["CurriculumCourseProgress"];

export interface GradeImportPreview {
  confirm_token: string;
  expires_in_seconds: number;
  valid_rows: number;
}

export interface GradeImportIssue {
  row: number;
  detail: string;
}

export const ATTENDANCE_COMPONENT = "Điểm chuyên cần";
export const EXAM_COMPONENT = "Điểm thi";
export const PASS_SCORE = 5;

export function componentIssues(components: Pick<GradeComponent, "name" | "weight">[]): string[] {
  const issues: string[] = [];
  const total = components.reduce((sum, item) => sum + Number(item.weight), 0);
  const names = components.map((item) => item.name);
  if (names.filter((name) => name === ATTENDANCE_COMPONENT).length !== 1) {
    issues.push(`Cần đúng một thành phần tên "${ATTENDANCE_COMPONENT}".`);
  }
  if (names.filter((name) => name === EXAM_COMPONENT).length !== 1) {
    issues.push(`Cần đúng một thành phần tên "${EXAM_COMPONENT}".`);
  }
  if (components.length < 3)
    issues.push("Cần ít nhất ba thành phần điểm (có ít nhất một bài kiểm tra).");
  if (Math.abs(total - 100) > 0.001) issues.push(`Tổng trọng số phải bằng 100% (hiện ${total}%).`);
  return issues;
}
