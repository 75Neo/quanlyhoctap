import type { components } from "#shared/types/api";

export type User = components["schemas"]["UserResponse"];
export type UserStatus = components["schemas"]["UserStatus"];

export const USER_STATUSES = ["ACTIVE", "LOCKED", "DISABLED"] as const;

export const USER_STATUS_LABELS: Record<UserStatus, string> = {
  ACTIVE: "Đang hoạt động",
  LOCKED: "Tạm khoá",
  DISABLED: "Đã vô hiệu hoá",
};

export const USER_STATUS_DOT: Record<UserStatus, string> = {
  ACTIVE: "bg-success",
  LOCKED: "bg-warning",
  DISABLED: "bg-error",
};

export const USER_STATUS: Record<
  UserStatus,
  { label: string; tone: "success" | "warning" | "error" }
> = {
  ACTIVE: { label: USER_STATUS_LABELS.ACTIVE, tone: "success" },
  LOCKED: { label: USER_STATUS_LABELS.LOCKED, tone: "warning" },
  DISABLED: { label: USER_STATUS_LABELS.DISABLED, tone: "error" },
};
