<script setup lang="ts">
import { ArrowUpRight, ShieldCheck } from "@lucide/vue";
import { computed } from "vue";

import { ROLE_LABELS, type Role } from "#shared/types/role";
import AccountLockedNotice from "@/components/account/AccountLockedNotice.vue";
import LecturerDashboard from "@/components/dashboard/LecturerDashboard.vue";
import StaffDashboard from "@/components/dashboard/StaffDashboard.vue";
import StudentDashboard from "@/components/dashboard/StudentDashboard.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useSessionStore } from "@/stores/session";

definePage({ meta: { title: "Tổng quan" } });

const session = useSessionStore();

const roleLabel = computed(() => (session.role ? ROLE_LABELS[session.role] : ""));
const firstName = computed(() => session.user?.full_name?.trim().split(/\s+/).at(-1) ?? "bạn");
const greeting = computed(() => {
  const hour = new Date().getHours();
  if (hour < 11) return "Chào buổi sáng";
  if (hour < 14) return "Chào buổi trưa";
  if (hour < 18) return "Chào buổi chiều";
  return "Chào buổi tối";
});

const PRIMARY_ACTION: Record<Role, { title: string; to: string }> = {
  ADMIN: { title: "Quản lý tài khoản", to: "/admin/accounts" },
  ACADEMIC_AFFAIRS: { title: "Lớp học phần", to: "/academic/course-classes" },
  LECTURER: { title: "Lịch giảng dạy", to: "/teaching/schedule" },
  STUDENT: { title: "Đăng ký học phần", to: "/student/registration" },
};
const TAGLINE: Record<Role, string> = {
  ADMIN: "Quản lý tài khoản, hồ sơ và thông báo của toàn trường.",
  ACADEMIC_AFFAIRS: "Theo dõi lớp học phần, đợt đăng ký và danh mục đào tạo.",
  LECTURER: "Lịch dạy hôm nay, lớp phụ trách và bảng điểm của bạn.",
  STUDENT: "Lịch học, kết quả và tiến độ đào tạo của bạn ở cùng một nơi.",
};
const action = computed(() => (session.role ? PRIMARY_ACTION[session.role] : null));
</script>

<template>
  <div>
    <PageHeader v-if="session.isLocked" eyebrow="Bảng điều khiển" title="Tổng quan" />
    <AccountLockedNotice v-if="session.isLocked" />

    <div v-else class="grid gap-8">
      <section
        class="relative isolate flex flex-col gap-6 overflow-hidden rounded-[1.75rem] bg-[linear-gradient(120deg,var(--color-brand-900),var(--color-brand-700))] px-6 py-7 text-white sm:px-10 sm:py-9 lg:flex-row lg:items-center lg:justify-between"
      >
        <div
          aria-hidden="true"
          class="pointer-events-none absolute -top-24 right-0 -z-10 size-[22rem] rounded-full border border-white/15 shadow-[0_0_0_48px_rgb(255_255_255/0.04),0_0_0_100px_rgb(255_255_255/0.03)]"
        />
        <div class="min-w-0">
          <p
            class="text-brand-100 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-[11px] font-bold tracking-[0.14em] uppercase"
          >
            <ShieldCheck aria-hidden="true" :size="14" /> {{ roleLabel }}
          </p>
          <h1 class="mt-4 text-3xl leading-tight font-extrabold tracking-[-0.035em] sm:text-4xl">
            {{ greeting }}, <span class="text-brand-200">{{ firstName }}.</span>
          </h1>
          <p class="mt-2 max-w-xl text-sm leading-6 text-white/75">
            {{ TAGLINE[session.role ?? "STUDENT"] }}
          </p>
        </div>
        <AppButton
          v-if="action"
          :append-icon="ArrowUpRight"
          class="text-brand-800 shrink-0 self-start bg-white lg:self-center"
          size="large"
          :to="action.to"
          tone="plain"
        >
          {{ action.title }}
        </AppButton>
      </section>

      <StudentDashboard v-if="session.role === 'STUDENT'" />
      <LecturerDashboard v-else-if="session.role === 'LECTURER'" />
      <StaffDashboard v-else />
    </div>
  </div>
</template>
