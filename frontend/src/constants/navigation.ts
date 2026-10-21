import type { LucideIcon } from "@lucide/vue";
import {
  Bell,
  BookOpen,
  CalendarCheck,
  CalendarClock,
  CalendarDays,
  ClipboardCheck,
  ClipboardList,
  DoorOpen,
  GraduationCap,
  LayoutDashboard,
  KeyRound,
  Library,
  PenLine,
  Send,
  TrendingUp,
  UserCog,
  Users,
} from "@lucide/vue";
import type { Role } from "@/types/role";

/**
 * Menu for the four roles in `docs/usecase-diagram.mmd`. Each entry only says where a
 * module will live; a path with no page yet falls through to `src/pages/[...path].vue`.
 */
export interface NavItem {
  title: string;
  to: string;
  icon: LucideIcon;
}

export interface NavGroup {
  /** Omitted for the first group, which renders without a subheader. */
  title?: string;
  items: NavItem[];
}

const dashboard: NavItem = { title: "Tổng quan", to: "/dashboard", icon: LayoutDashboard };
const viewNotifications: NavItem = { title: "Thông báo", to: "/notifications", icon: Bell };
const sentNotifications: NavItem = { title: "Đã gửi", to: "/notifications/sent", icon: Send };

/** `sendTitle` is omitted for roles that cannot send anything (STUDENT). */
function notificationGroup(sendTitle?: string): NavGroup {
  const items = [viewNotifications];

  if (sendTitle) {
    items.push({ title: sendTitle, to: "/notifications/new", icon: Send }, sentNotifications);
  }

  return { title: "Thông báo", items };
}

const NAVIGATION: Record<Role, NavGroup[]> = {
  STUDENT: [
    { items: [dashboard] },
    {
      title: "Học tập",
      items: [
        { title: "Lớp học phần", to: "/course-classes", icon: BookOpen },
        { title: "Lịch học & lịch thi", to: "/schedule", icon: CalendarDays },
        { title: "Kết quả học tập", to: "/results", icon: ClipboardList },
        { title: "Tiến độ học tập", to: "/progress", icon: TrendingUp },
        { title: "Chương trình học", to: "/curriculum", icon: GraduationCap },
      ],
    },
    notificationGroup(),
  ],

  LECTURER: [
    { items: [dashboard] },
    {
      title: "Giảng dạy",
      items: [
        { title: "Lịch giảng dạy", to: "/teaching-schedule", icon: CalendarClock },
        { title: "Lớp của tôi", to: "/teaching-classes", icon: Users },
        { title: "Điểm danh", to: "/attendance", icon: ClipboardCheck },
        { title: "Nhập điểm", to: "/grades", icon: PenLine },
      ],
    },
    {
      title: "Học tập",
      items: [{ title: "Chương trình học", to: "/curriculum", icon: GraduationCap }],
    },
    notificationGroup("Gửi thông báo cho lớp"),
  ],

  ACADEMIC_AFFAIRS: [
    { items: [dashboard] },
    {
      title: "Học vụ",
      items: [
        { title: "Chương trình học", to: "/curriculum", icon: GraduationCap },
        { title: "Học kì & học phần", to: "/semesters", icon: Library },
        { title: "Lớp học phần", to: "/course-classes", icon: BookOpen },
        { title: "Đợt đăng ký", to: "/registration-periods", icon: CalendarCheck },
        { title: "Lịch học & lịch thi", to: "/schedule", icon: CalendarDays },
        { title: "Phòng học", to: "/rooms", icon: DoorOpen },
      ],
    },
    notificationGroup("Gửi thông báo học vụ"),
  ],

  ADMIN: [
    { items: [dashboard] },
    {
      title: "Quản trị",
      items: [
        { title: "Tài khoản", to: "/admin/accounts", icon: UserCog },
        { title: "Khôi phục mật khẩu", to: "/admin/password-recovery", icon: KeyRound },
      ],
    },
    notificationGroup("Gửi thông báo chung"),
  ],
};

/** Navigation groups for `role`, in display order. */
export function navigationFor(role: Role): NavGroup[] {
  return NAVIGATION[role];
}
