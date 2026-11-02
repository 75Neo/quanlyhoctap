<script setup lang="ts">
import AppButton from "@/components/ui/AppButton.vue";
import { VCard } from "vuetify/components/VCard";
import { VChip } from "vuetify/components/VChip";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  CalendarDays,
  KeyRound,
  ShieldCheck,
  UserCog,
} from "@lucide/vue";
import { computed } from "vue";
import AccountLockedNotice from "@/components/account/AccountLockedNotice.vue";
import PageHeader from "@/components/PageHeader.vue";
import { useSessionStore } from "@/stores/session";
import { ROLE_LABELS } from "#shared/types/role";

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
];
</script>

<template>
  <div>
    <PageHeader
      :description="`Không gian làm việc dành cho ${roleLabel.toLowerCase()}.`"
      eyebrow="Bảng điều khiển"
      title="Tổng quan"
    >
      <template #actions>
        <VChip
          class="rounded-control font-bold text-primary"
          :prepend-icon="ShieldCheck"
          variant="tonal"
        >
          {{ roleLabel }}
        </VChip>
      </template>
    </PageHeader>

    <AccountLockedNotice v-if="session.isLocked" />

    <div v-else class="grid gap-8">
      <section
        class="relative isolate overflow-hidden rounded-[2rem] bg-[linear-gradient(135deg,var(--color-brand-900),var(--color-brand-700))] p-8 text-white sm:p-12"
      >
        <div
          aria-hidden="true"
          class="pointer-events-none absolute -top-40 -right-16 -z-10 size-[32rem] rounded-full border border-white/15 shadow-[0_0_0_60px_rgb(255_255_255/0.04),0_0_0_130px_rgb(255_255_255/0.03)]"
        />
        <p
          class="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-1.5 text-[11px] font-bold tracking-[0.16em] text-brand-100 uppercase"
        >
          <CalendarDays aria-hidden="true" :size="14" /> Cổng đào tạo số
        </p>
        <h2
          class="mt-6 max-w-2xl text-4xl leading-tight font-extrabold tracking-[-0.035em] sm:text-5xl"
        >
          {{ greeting }},<br />
          <span class="text-brand-200">{{ firstName }}.</span>
        </h2>
        <p class="mt-4 max-w-lg text-[15px] leading-7 text-white/75">
          Mọi công cụ cần thiết để quản lý và theo dõi công việc học tập của bạn đều ở đây.
        </p>
        <AppButton
          v-if="session.role === 'ADMIN'"
          :append-icon="ArrowUpRight"
          class="mt-8 bg-white text-brand-800"
          size="large"
          to="/admin/accounts"
          tone="plain"
        >
          Quản lý tài khoản
        </AppButton>
      </section>

      <section v-if="session.role === 'ADMIN'">
        <div class="mb-5 flex items-end justify-between gap-4">
          <h2 class="text-xl font-extrabold tracking-[-0.03em] text-ink">Công cụ quản trị</h2>
          <span class="hidden text-xs text-ink-mute sm:block">Chọn chức năng bạn cần</span>
        </div>
        <div class="grid gap-5 md:grid-cols-2">
          <VCard
            v-for="tool in adminTools"
            :key="tool.to"
            class="group rounded-3xl border border-line bg-card p-6 transition-shadow duration-300 hover:shadow-[0_24px_60px_-40px_rgb(31_96_91/0.5)] sm:p-7"
            :to="tool.to"
            variant="flat"
          >
            <div class="mb-8 flex items-start justify-between">
              <span class="grid size-13 place-items-center rounded-2xl bg-brand-50 text-brand-700">
                <component :is="tool.icon" aria-hidden="true" :size="24" :stroke-width="1.6" />
              </span>
              <ArrowUpRight
                aria-hidden="true"
                class="text-ink-mute transition-transform duration-300 group-hover:translate-x-1 group-hover:-translate-y-1"
                :size="20"
              />
            </div>
            <p class="text-[11px] font-extrabold tracking-[0.16em] text-brand-500 uppercase">
              {{ tool.label }}
            </p>
            <h3 class="mt-1 text-xl font-extrabold tracking-[-0.03em] text-ink">
              {{ tool.title }}
            </h3>
            <p class="mt-2 text-sm leading-7 text-ink-soft">{{ tool.description }}</p>
          </VCard>
        </div>
      </section>

      <VCard
        v-else
        class="flex flex-col items-start gap-4 rounded-3xl border border-line bg-card p-7 sm:p-9"
        variant="flat"
      >
        <span class="grid size-13 place-items-center rounded-2xl bg-brand-50 text-brand-700">
          <BookOpen aria-hidden="true" :size="24" :stroke-width="1.6" />
        </span>
        <h2 class="text-xl font-extrabold tracking-tight text-ink">
          Không gian đang được hoàn thiện
        </h2>
        <p class="max-w-xl text-sm leading-7 text-ink-soft">
          Các chức năng học tập và đào tạo dành cho {{ roleLabel.toLowerCase() }} sẽ sớm được cập
          nhật. Bạn có thể quản lý tài khoản cá nhân trong lúc này.
        </p>
        <AppButton :append-icon="ArrowRight" to="/change-password" tone="tonal">
          Bảo mật tài khoản
        </AppButton>
      </VCard>
    </div>
  </div>
</template>
