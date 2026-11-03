import type { components } from "#shared/types/api";
import type { StatusMap } from "#shared/types/status";

type Schemas = components["schemas"];

export type RegistrationPeriod = Schemas["RegistrationPeriodResponse"];
export type RegistrationPeriodStatus = Schemas["RegistrationPeriodStatus"];
export type Enrollment = Schemas["EnrollmentResponse"];
export type EnrollmentStatus = Schemas["EnrollmentStatus"];
export type CourseResult = Schemas["CourseResult"];

export const REGISTRATION_PERIOD_STATUS: StatusMap<RegistrationPeriodStatus> = {
  SCHEDULED: { label: "Sắp mở", tone: "info" },
  OPEN: { label: "Đang mở", tone: "success" },
  CLOSED: { label: "Đã đóng", tone: "neutral" },
};

export const ENROLLMENT_STATUS: StatusMap<EnrollmentStatus> = {
  REGISTERED: { label: "Đã đăng ký", tone: "info" },
  COMPLETED: { label: "Hoàn thành", tone: "success" },
  CANCELLED: { label: "Đã huỷ", tone: "neutral" },
};

export const COURSE_RESULT: StatusMap<CourseResult> = {
  PASS: { label: "Đạt", tone: "success" },
  FAIL: { label: "Không đạt", tone: "error" },
  INCOMPLETE: { label: "Chưa hoàn thành", tone: "warning" },
};
