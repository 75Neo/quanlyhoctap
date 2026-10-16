/**
 * Roles — copied verbatim from the `USER` entity in `docs/er-diagram.mmd`:
 * `ADMIN | STUDENT | LECTURER | ACADEMIC_AFFAIRS`.
 */
export const ROLES = ["ADMIN", "ACADEMIC_AFFAIRS", "LECTURER", "STUDENT"] as const;

export type Role = (typeof ROLES)[number];

/** Human readable label for each role, used by the user menu and page headers. */
export const ROLE_LABELS: Record<Role, string> = {
  ADMIN: "Quản trị viên",
  ACADEMIC_AFFAIRS: "Cán bộ giáo vụ",
  LECTURER: "Giảng viên",
  STUDENT: "Sinh viên",
};

/** Every role lands here after signing in — see `docs/usecase-diagram.mmd`. */
export const HOME_ROUTE = "/dashboard";
