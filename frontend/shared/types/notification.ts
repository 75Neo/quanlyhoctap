import type { components } from "#shared/types/api";
import type { Role } from "#shared/types/role";
import type { StatusMap } from "#shared/types/status";

type Schemas = components["schemas"];

export type Notification = Schemas["NotificationResponse"];
export type InboxNotification = Schemas["InboxNotificationResponse"];
export type NotificationType = Schemas["NotificationType"];
export type NotificationStatus = Schemas["NotificationStatus"];

export const NOTIFICATION_TYPE_LABELS: Record<NotificationType, string> = {
  CLASS: "Lớp học phần",
  ACADEMIC: "Học vụ",
  GENERAL: "Chung",
};

export const NOTIFICATION_STATUS: StatusMap<NotificationStatus> = {
  DRAFT: { label: "Bản nháp", tone: "info" },
  PUBLISHED: { label: "Đã gửi", tone: "success" },
  ARCHIVED: { label: "Đã thu hồi", tone: "neutral" },
};

export const SENDABLE_TYPES: Partial<Record<Role, NotificationType[]>> = {
  ADMIN: ["GENERAL"],
  ACADEMIC_AFFAIRS: ["ACADEMIC", "GENERAL"],
  LECTURER: ["CLASS"],
};
