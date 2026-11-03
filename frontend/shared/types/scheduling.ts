import type { components } from "#shared/types/api";
import type { StatusMap } from "#shared/types/status";

type Schemas = components["schemas"];

export type Room = Schemas["RoomResponse"];
export type RoomStatus = Schemas["RoomStatus"];
export type LessonPeriod = Schemas["LessonPeriodResponse"];
export type CourseClass = Schemas["CourseClassResponse"];
export type CourseClassStatus = Schemas["CourseClassStatus"];
export type GradingStatus = Schemas["GradingStatus"];
export type TeachingAssignment = Schemas["TeachingAssignmentResponse"];
export type ClassSchedule = Schemas["ClassScheduleResponse"];
export type ClassSession = Schemas["ClassSessionResponse"];
export type ClassSessionStatus = Schemas["ClassSessionStatus"];
export type ExamSchedule = Schemas["ExamScheduleResponse"];
export type ExamScheduleStatus = Schemas["ExamScheduleStatus"];
export type ExamType = Schemas["ExamType"];
export type Attendance = Schemas["AttendanceResponse"];
export type AttendanceStatus = Schemas["AttendanceStatus"];
export type CalendarEvent = Schemas["CalendarEvent"];
export type RosterStudent = Schemas["ClassRosterStudent"];

export const ROOM_STATUS: StatusMap<RoomStatus> = {
  AVAILABLE: { label: "Sẵn sàng", tone: "success" },
  UNAVAILABLE: { label: "Không sử dụng", tone: "neutral" },
};

export const COURSE_CLASS_STATUS: StatusMap<CourseClassStatus> = {
  DRAFT: { label: "Bản nháp", tone: "info" },
  OPEN: { label: "Đang mở", tone: "success" },
  CLOSED: { label: "Đã đóng", tone: "neutral" },
  CANCELLED: { label: "Đã huỷ", tone: "error" },
};

export const GRADING_STATUS: StatusMap<GradingStatus> = {
  DRAFT: { label: "Chưa chốt điểm", tone: "warning" },
  FINALIZED: { label: "Đã chốt điểm", tone: "success" },
};

export const SESSION_STATUS: StatusMap<ClassSessionStatus> = {
  SCHEDULED: { label: "Theo lịch", tone: "info" },
  COMPLETED: { label: "Đã dạy", tone: "success" },
  CANCELLED: { label: "Đã huỷ", tone: "error" },
};

export const EXAM_STATUS: StatusMap<ExamScheduleStatus> = SESSION_STATUS;

export const EXAM_TYPE_LABELS: Record<ExamType, string> = {
  MIDTERM: "Giữa kỳ",
  FINAL: "Cuối kỳ",
  OTHER: "Khác",
};

export const ATTENDANCE_STATUS: StatusMap<AttendanceStatus> = {
  PRESENT: { label: "Có mặt", tone: "success" },
  LATE: { label: "Đi muộn", tone: "warning" },
  EXCUSED: { label: "Vắng có phép", tone: "info" },
  ABSENT: { label: "Vắng", tone: "error" },
};

export const DAYS_OF_WEEK: Record<number, string> = {
  1: "Thứ Hai",
  2: "Thứ Ba",
  3: "Thứ Tư",
  4: "Thứ Năm",
  5: "Thứ Sáu",
  6: "Thứ Bảy",
  7: "Chủ nhật",
};
