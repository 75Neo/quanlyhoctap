<script setup lang="ts">
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  KeyRound,
  Layers3,
  ShieldCheck,
  UserCog,
} from "@lucide/vue";
import { computed } from "vue";
import { useSessionStore } from "@/stores/session";
import { ROLE_LABELS } from "@/types/role";

definePage({ meta: { title: "Tổng quan" } });

const session = useSessionStore();

const roleLabel = computed(() => (session.role ? ROLE_LABELS[session.role] : ""));
const firstName = computed(() => session.user?.full_name?.trim().split(/\s+/).at(-1) ?? "bạn");

const adminTools = [
  {
    title: "Tài khoản",
    description: "Tạo tài khoản và quản lý quyền truy cập.",
    to: "/admin/accounts",
    icon: UserCog,
    number: "01",
    label: "QUẢN LÝ TRUY CẬP",
  },
  {
    title: "Khôi phục mật khẩu",
    description: "Xử lý yêu cầu đặt lại mật khẩu.",
    to: "/admin/password-recovery",
    icon: KeyRound,
    number: "02",
    label: "BẢO MẬT TÀI KHOẢN",
  },
];
</script>

<template>
  <div class="space-y-9">
    <header class="mb-1 flex flex-wrap items-end justify-between gap-3">
      <div>
        <span class="eyebrow mb-3">Hệ thống / Bảng điều khiển</span>
        <h1 class="page-title">Tổng quan</h1>
        <p class="page-description mt-3">
          Không gian làm việc dành cho {{ roleLabel.toLowerCase() }}.
        </p>
      </div>
      <v-chip color="primary" variant="tonal" size="small"
        ><ShieldCheck :size="14" class="mr-2" /> {{ roleLabel }}</v-chip
      >
    </header>

    <section class="relative isolate overflow-hidden rounded-[28px] bg-[#1e5149] text-white">
      <div
        aria-hidden="true"
        class="pointer-events-none absolute -top-40 -right-15 size-[530px] rounded-full border border-white/15 shadow-[0_0_0_62px_#ffffff08,0_0_0_130px_#ffffff08]"
      />
      <div
        class="relative z-1 grid items-center gap-10 p-8 sm:p-12 lg:grid-cols-[1.3fr_1fr] lg:p-14"
      >
        <div>
          <div
            class="mb-6 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-[10px] font-bold tracking-wider uppercase text-[#c1e0d1]"
          >
            <span class="size-1.5 rounded-full bg-[#a6d9b9]" /> Cổng đào tạo số
          </div>
          <h2
            class="max-w-xl text-[clamp(30px,3.5vw,52px)] leading-[1.2] font-extrabold tracking-[-.035em]"
          >
            Chào mừng trở lại,<br /><span class="text-[#b9e1c9]">{{ firstName }}.</span>
          </h2>
          <p class="mt-5 max-w-md text-sm leading-7 text-[#d1e4dc]">
            Mọi công cụ cần thiết để quản lý và theo dõi công việc học tập của bạn đều ở đây.
          </p>
          <v-btn
            v-if="session.role === 'ADMIN'"
            to="/admin/accounts"
            color="white"
            class="mt-8 !text-[#20584d]"
            size="large"
            :append-icon="ArrowUpRight"
            >Quản lý tài khoản</v-btn
          >
        </div>
        <div class="relative hidden justify-center lg:flex" aria-hidden="true">
          <div
            class="w-full max-w-[320px] rounded-[26px] border border-white/25 bg-white/10 p-3 shadow-[0_24px_55px_#0d302646] backdrop-blur-[3px]"
          >
            <div class="rounded-[19px] bg-[#f7faf6] p-6 text-[#20483d]">
              <div class="flex items-center justify-between">
                <span class="text-[10px] font-extrabold tracking-[.16em] text-[#7b9e8b]"
                  >YOUR WORKSPACE</span
                ><Layers3 :size="20" :stroke-width="1.5" />
              </div>
              <div class="mt-8 grid size-14 place-items-center rounded-2xl bg-[#dcebe1]">
                <BookOpen :size="28" :stroke-width="1.5" />
              </div>
              <p class="mt-5 text-xl font-extrabold tracking-tight">Học tập hiệu quả</p>
              <p class="mt-2 text-xs leading-6 text-[#718779]">
                Tất cả trong một không gian được thiết kế dành cho bạn.
              </p>
              <div class="mt-7 flex gap-2">
                <span class="h-1.5 w-18 rounded-full bg-[#327d62]" /><span
                  class="h-1.5 w-7 rounded-full bg-[#d5e5d7]"
                /><span class="h-1.5 w-7 rounded-full bg-[#d5e5d7]" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section v-if="session.role === 'ADMIN'">
      <div class="mb-5 flex items-end justify-between gap-4">
        <div>
          <span class="eyebrow mb-2">Công cụ quản trị</span>
          <h2 class="text-xl font-extrabold tracking-[-.04em] text-ink">Bắt đầu công việc</h2>
        </div>
        <span class="hidden text-xs text-ink-soft sm:block">Lựa chọn chức năng bạn cần</span>
      </div>
      <div class="grid gap-5 md:grid-cols-2">
        <v-card
          v-for="tool in adminTools"
          :key="tool.to"
          :to="tool.to"
          class="surface-panel group p-6 sm:p-7"
          variant="flat"
        >
          <div class="mb-10 flex items-start justify-between">
            <span class="grid size-13 place-items-center rounded-2xl bg-[#e7f1e9] text-[#246454]"
              ><component :is="tool.icon" :size="25" :stroke-width="1.6" /></span
            ><ArrowUpRight
              :size="20"
              class="text-[#8aa296] transition-transform duration-300 group-hover:translate-x-1 group-hover:-translate-y-1"
            />
          </div>
          <p class="mb-2 text-[10px] font-extrabold tracking-[.16em] text-[#89a397]">
            {{ tool.label }} / {{ tool.number }}
          </p>
          <h3 class="text-xl font-extrabold tracking-[-.04em] text-ink">{{ tool.title }}</h3>
          <p class="mt-2 text-sm leading-7 text-ink-soft">{{ tool.description }}</p>
          <div class="mt-6 flex items-center gap-2 text-xs font-bold text-brand">
            Mở chức năng <ArrowRight :size="16" />
          </div>
        </v-card>
      </div>
    </section>

    <v-card v-else class="surface-panel flex flex-col items-start gap-4 p-7 sm:p-9" variant="flat">
      <span class="grid size-13 place-items-center rounded-2xl bg-[#e8f2ec] text-brand"
        ><BookOpen :size="25" :stroke-width="1.6"
      /></span>
      <h2 class="text-xl font-extrabold tracking-tight text-ink">
        Không gian đang được hoàn thiện
      </h2>
      <p class="max-w-xl text-sm leading-7 text-ink-soft">
        Các chức năng học tập và đào tạo dành cho {{ roleLabel.toLowerCase() }} sẽ sớm được cập
        nhật. Bạn có thể quản lý tài khoản cá nhân trong lúc này.
      </p>
      <v-btn to="/change-password" color="primary" variant="tonal" :append-icon="ArrowRight"
        >Bảo mật tài khoản</v-btn
      >
    </v-card>
  </div>
</template>
