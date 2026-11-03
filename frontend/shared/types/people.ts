import type { components } from "#shared/types/api";
import type { StatusMap } from "#shared/types/status";

type Schemas = components["schemas"];

export type StudentProfile = Schemas["StudentProfileResponse"];
export type StudentStatus = Schemas["StudentStatus"];
export type LecturerProfile = Schemas["LecturerProfileResponse"];
export type LecturerStatus = Schemas["LecturerStatus"];

export const STUDENT_STATUS: StatusMap<StudentStatus> = {
  ACTIVE: { label: "Đang học", tone: "success" },
  SUSPENDED: { label: "Tạm dừng", tone: "warning" },
  GRADUATED: { label: "Đã tốt nghiệp", tone: "info" },
  DROPPED: { label: "Thôi học", tone: "error" },
};

export const LECTURER_STATUS: StatusMap<LecturerStatus> = {
  ACTIVE: { label: "Đang công tác", tone: "success" },
  INACTIVE: { label: "Ngừng công tác", tone: "neutral" },
};

export function lecturerLabel(lecturer: Pick<LecturerProfile, "lecturer_code" | "academic_title">) {
  return lecturer.academic_title
    ? `${lecturer.lecturer_code} · ${lecturer.academic_title}`
    : lecturer.lecturer_code;
}
