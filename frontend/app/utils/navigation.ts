import type { LucideIcon } from "@lucide/vue";
import {
  Bell,
  BookCopy,
  BookOpen,
  CalendarClock,
  CalendarDays,
  CalendarRange,
  ChartNoAxesColumn,
  ClipboardList,
  Clock,
  DoorOpen,
  GraduationCap,
  KeyRound,
  LayoutDashboard,
  ListChecks,
  Megaphone,
  NotebookPen,
  Presentation,
  Route,
  School,
  Send,
  UserCog,
} from "@lucide/vue";

import type { Role } from "#shared/types/role";

export interface NavItem {
  title: string;
  to: string;
  icon: LucideIcon;
}

export interface NavGroup {
  title?: string;
  items: NavItem[];
}

const dashboard: NavItem = { title: "Tổng quan", to: "/dashboard", icon: LayoutDashboard };
const inbox: NavItem = { title: "Hộp thư thông báo", to: "/notifications", icon: Bell };
const sent: NavItem = { title: "Gửi thông báo", to: "/notifications/sent", icon: Send };
const home: NavGroup = { items: [dashboard, inbox] };

const students: NavItem = { title: "Sinh viên", to: "/people/students", icon: GraduationCap };
const lecturers: NavItem = { title: "Giảng viên", to: "/people/lecturers", icon: Presentation };

const catalog: NavGroup = {
  title: "Danh mục đào tạo",
  items: [
    { title: "Năm học", to: "/academic/years", icon: CalendarRange },
    { title: "Học kỳ", to: "/academic/semesters", icon: CalendarDays },
    { title: "Học phần", to: "/academic/courses", icon: BookOpen },
    { title: "Chương trình đào tạo", to: "/academic/curriculums", icon: Route },
  ],
};

const operations: NavGroup = {
  title: "Tổ chức giảng dạy",
  items: [
    { title: "Lớp học phần", to: "/academic/course-classes", icon: School },
    { title: "Phòng học", to: "/academic/rooms", icon: DoorOpen },
    { title: "Tiết học", to: "/academic/lesson-periods", icon: Clock },
  ],
};

const registration: NavGroup = {
  title: "Đăng ký học phần",
  items: [
    { title: "Đợt đăng ký", to: "/academic/registration-periods", icon: CalendarClock },
    { title: "Ghi danh", to: "/academic/enrollments", icon: ClipboardList },
  ],
};

const NAVIGATION: Record<Role, NavGroup[]> = {
  STUDENT: [
    home,
    {
      title: "Học tập",
      items: [
        { title: "Đăng ký học phần", to: "/student/registration", icon: NotebookPen },
        { title: "Lớp đã đăng ký", to: "/student/enrollments", icon: ListChecks },
        { title: "Lịch học và lịch thi", to: "/student/schedule", icon: CalendarDays },
        { title: "Kết quả học tập", to: "/student/results", icon: ChartNoAxesColumn },
        { title: "Tiến độ đào tạo", to: "/student/progress", icon: Route },
      ],
    },
  ],
  LECTURER: [
    home,
    {
      title: "Giảng dạy",
      items: [
        { title: "Lịch giảng dạy", to: "/teaching/schedule", icon: CalendarDays },
        { title: "Lớp của tôi", to: "/teaching/classes", icon: BookCopy },
        { title: "Chương trình đào tạo", to: "/academic/curriculums", icon: Route },
        sent,
      ],
    },
  ],
  ACADEMIC_AFFAIRS: [
    home,
    catalog,
    operations,
    registration,
    { title: "Hồ sơ và thông báo", items: [students, lecturers, sent] },
  ],
  ADMIN: [
    home,
    {
      title: "Quản trị",
      items: [
        { title: "Tài khoản", to: "/admin/accounts", icon: UserCog },
        { title: "Khôi phục mật khẩu", to: "/admin/password-recovery", icon: KeyRound },
        students,
        lecturers,
        { ...sent, icon: Megaphone },
      ],
    },
    {
      title: "Tra cứu đào tạo",
      items: [...catalog.items, ...operations.items, ...registration.items],
    },
  ],
};

export function navigationFor(role: Role, locked = false): NavGroup[] {
  return locked ? [{ items: [dashboard] }] : NAVIGATION[role];
}

export function matchNavigation(role: Role, locked: boolean, path: string) {
  let best: { group: NavGroup; item: NavItem } | null = null;
  for (const group of navigationFor(role, locked)) {
    for (const item of group.items) {
      const hit = path === item.to || path.startsWith(`${item.to}/`);
      if (hit && (!best || item.to.length > best.item.to.length)) best = { group, item };
    }
  }
  return best;
}
