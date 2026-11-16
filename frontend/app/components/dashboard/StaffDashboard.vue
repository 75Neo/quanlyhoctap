<script setup lang="ts">
import {
  Bell,
  BookOpen,
  CalendarClock,
  ClipboardList,
  GraduationCap,
  KeyRound,
  Megaphone,
  Presentation,
  Route,
  School,
  UserCog,
} from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import ShortcutGrid from "@/components/dashboard/ShortcutGrid.vue";
import StatTiles from "@/components/dashboard/StatTiles.vue";
import { useRegistrationPeriods } from "@/composables/useCatalog";
import { useRole } from "@/composables/useRole";
import { useUnreadCount } from "@/composables/useUnreadCount";
import { api } from "@/utils/api";
import { unwrap } from "@/utils/api-errors";

const { isAdmin } = useRole();
const unread = useUnreadCount();
const periods = useRegistrationPeriods();
const count = (key: string[], load: () => Promise<{ total: number }>, enabled = () => true) =>
  useQuery({ key: [...key, "count"], enabled, query: async () => (await load()).total });

const pending = count(
  ["admin", "password-recovery", "pending"],
  () =>
    unwrap(
      api.GET("/auth/password-recovery-requests", {
        params: { query: { page: 1, limit: 1, status: "PENDING" } },
      }),
    ),
  () => isAdmin.value,
);
const users = count(
  ["admin", "users"],
  () => unwrap(api.GET("/auth/users", { params: { query: { page: 1, limit: 1 } } })),
  () => isAdmin.value,
);
const openClasses = count(["course-classes", "open"], () =>
  unwrap(api.GET("/course-classes", { params: { query: { page: 1, limit: 1, status: "OPEN" } } })),
);
const students = count(["students"], () =>
  unwrap(api.GET("/students", { params: { query: { page: 1, limit: 1 } } })),
);

const stats = computed(() => [
  ...(isAdmin.value
    ? [
        {
          label: "Tài khoản",
          value: users.data.value ?? "—",
          icon: UserCog,
          to: "/admin/accounts",
        },
        {
          label: "Chờ khôi phục",
          value: pending.data.value ?? "—",
          hint: "yêu cầu mật khẩu",
          icon: KeyRound,
          to: "/admin/password-recovery",
        },
      ]
    : [
        {
          label: "Đợt đăng ký mở",
          value: periods.items.value.filter((item) => item.status === "OPEN").length,
          icon: CalendarClock,
          to: "/academic/registration-periods",
        },
        {
          label: "Lớp đang mở",
          value: openClasses.data.value ?? "—",
          icon: School,
          to: "/academic/course-classes",
        },
      ]),
  {
    label: "Sinh viên",
    value: students.data.value ?? "—",
    hint: "hồ sơ",
    icon: GraduationCap,
    to: "/people/students",
  },
  { label: "Chưa đọc", value: unread.value, hint: "thông báo", icon: Bell, to: "/notifications" },
]);

const adminTools = [
  {
    title: "Tài khoản",
    description: "Tạo tài khoản, phân quyền và khoá truy cập khi cần.",
    to: "/admin/accounts",
    icon: UserCog,
    label: "Quản lý truy cập",
  },
  {
    title: "Khôi phục mật khẩu",
    description: "Xác minh và cấp liên kết đặt lại mật khẩu.",
    to: "/admin/password-recovery",
    icon: KeyRound,
    label: "Bảo mật tài khoản",
  },
  {
    title: "Hồ sơ sinh viên",
    description: "Gắn mã sinh viên và chương trình đào tạo cho tài khoản.",
    to: "/people/students",
    icon: GraduationCap,
    label: "Hồ sơ",
  },
  {
    title: "Hồ sơ giảng viên",
    description: "Mã giảng viên, học hàm học vị và tình trạng công tác.",
    to: "/people/lecturers",
    icon: Presentation,
    label: "Hồ sơ",
  },
  {
    title: "Thông báo chung",
    description: "Gửi thông báo tới toàn bộ hoặc một nhóm người dùng.",
    to: "/notifications/sent",
    icon: Megaphone,
    label: "Truyền thông",
  },
];
const affairsTools = [
  {
    title: "Lớp học phần",
    description: "Mở lớp, phân công giảng viên, xếp lịch học và lịch thi.",
    to: "/academic/course-classes",
    icon: School,
    label: "Tổ chức giảng dạy",
  },
  {
    title: "Đợt đăng ký",
    description: "Tạo, mở và đóng đợt đăng ký học phần.",
    to: "/academic/registration-periods",
    icon: CalendarClock,
    label: "Đăng ký học phần",
  },
  {
    title: "Ghi danh",
    description: "Ghi danh thay, đổi đợt hoặc huỷ đăng ký cho sinh viên.",
    to: "/academic/enrollments",
    icon: ClipboardList,
    label: "Đăng ký học phần",
  },
  {
    title: "Học phần",
    description: "Danh mục học phần, tín chỉ và điều kiện tiên quyết.",
    to: "/academic/courses",
    icon: BookOpen,
    label: "Danh mục đào tạo",
  },
  {
    title: "Chương trình đào tạo",
    description: "Khung chương trình theo học kỳ đề xuất.",
    to: "/academic/curriculums",
    icon: Route,
    label: "Danh mục đào tạo",
  },
  {
    title: "Thông báo học vụ",
    description: "Gửi thông báo học vụ hoặc thông báo chung.",
    to: "/notifications/sent",
    icon: Megaphone,
    label: "Truyền thông",
  },
];
</script>

<template>
  <div class="grid gap-8">
    <StatTiles :stats="stats" />
    <ShortcutGrid
      :title="isAdmin ? 'Công cụ quản trị' : 'Công việc đào tạo'"
      :tools="isAdmin ? adminTools : affairsTools"
    />
  </div>
</template>
