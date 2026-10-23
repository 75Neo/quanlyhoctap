import type { LucideIcon } from "@lucide/vue";
import { LayoutDashboard, KeyRound, UserCog } from "@lucide/vue";
import type { Role } from "@/types/role";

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
const home: NavGroup = { items: [dashboard] };

const NAVIGATION: Record<Role, NavGroup[]> = {
  STUDENT: [home],
  LECTURER: [home],
  ACADEMIC_AFFAIRS: [home],
  ADMIN: [
    home,
    {
      title: "Quản trị",
      items: [
        { title: "Tài khoản", to: "/admin/accounts", icon: UserCog },
        { title: "Khôi phục mật khẩu", to: "/admin/password-recovery", icon: KeyRound },
      ],
    },
  ],
};

export function navigationFor(role: Role): NavGroup[] {
  return NAVIGATION[role];
}
