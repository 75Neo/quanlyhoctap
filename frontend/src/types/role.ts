// Matches `USER.role` in `docs/er-diagram.mmd`.
export const ROLES = ["ADMIN", "ACADEMIC_AFFAIRS", "LECTURER", "STUDENT"] as const;

export type Role = (typeof ROLES)[number];

export const ROLE_LABELS: Record<Role, string> = {
  ADMIN: "Quản trị viên",
  ACADEMIC_AFFAIRS: "Cán bộ giáo vụ",
  LECTURER: "Giảng viên",
  STUDENT: "Sinh viên",
};

export const HOME_ROUTE = "/dashboard";
