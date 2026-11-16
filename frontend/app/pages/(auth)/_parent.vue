<script setup lang="ts">
import { BookOpenCheck, CalendarClock, ShieldCheck, Sparkles } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";

import AppLogo from "@/components/AppLogo.vue";

definePage({ meta: { public: true } });

const highlights = [
  {
    icon: BookOpenCheck,
    title: "Chương trình đào tạo",
    text: "Theo dõi học phần và tiến độ tích luỹ.",
  },
  { icon: CalendarClock, title: "Lịch học, lịch thi", text: "Mọi thay đổi được cập nhật tức thì." },
  {
    icon: ShieldCheck,
    title: "Truy cập an toàn",
    text: "Phiên đăng nhập được bảo vệ phía máy chủ.",
  },
];
</script>

<template>
  <main class="bg-canvas grid min-h-dvh w-full lg:grid-cols-[1.05fr_1fr]">
    <section
      aria-label="Giới thiệu hệ thống"
      class="relative isolate hidden flex-col overflow-hidden bg-[radial-gradient(ellipse_at_100%_0%,#3e796c_0,transparent_55%),linear-gradient(145deg,var(--color-brand-900),var(--color-brand-800)_60%,#23483e)] p-12 text-white lg:flex xl:p-16"
    >
      <div
        aria-hidden="true"
        class="pointer-events-none absolute -right-40 -bottom-56 -z-10 aspect-square w-[44rem] rounded-full border border-white/15 shadow-[0_0_0_70px_rgb(255_255_255/0.03),0_0_0_140px_rgb(255_255_255/0.03),0_0_0_210px_rgb(255_255_255/0.02)]"
      />

      <AppLogo inverted />

      <div class="my-auto max-w-xl py-16">
        <span
          class="text-brand-100 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-[11px] font-bold tracking-[0.16em] uppercase"
        >
          <Sparkles :size="14" /> Không gian học tập số
        </span>
        <h2 class="mt-8 text-5xl leading-[1.1] font-extrabold tracking-[-0.04em] xl:text-6xl">
          Kết nối tri thức.<br />
          <span class="text-brand-200">Kiến tạo tương lai.</span>
        </h2>
        <p class="mt-6 max-w-md text-[15px] leading-8 text-white/75">
          Một không gian thống nhất để quản lý đào tạo, đồng hành cùng giảng viên và sinh viên trên
          mỗi chặng đường học tập.
        </p>

        <ul class="mt-12 grid gap-3">
          <li
            v-for="item in highlights"
            :key="item.title"
            class="flex items-center gap-4 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 backdrop-blur-sm"
          >
            <span class="grid size-10 shrink-0 place-items-center rounded-xl bg-white/10">
              <component :is="item.icon" aria-hidden="true" :size="19" :stroke-width="1.7" />
            </span>
            <span>
              <span class="block text-sm font-bold">{{ item.title }}</span>
              <span class="block text-xs text-white/65">{{ item.text }}</span>
            </span>
          </li>
        </ul>
      </div>

      <p class="border-t border-white/15 pt-6 text-xs text-white/55">© 2026 · Quản lý học tập</p>
    </section>

    <section
      aria-label="Tài khoản"
      class="flex min-h-dvh flex-col items-center justify-center px-4 py-10 sm:px-8 lg:px-14"
    >
      <div class="w-full max-w-md">
        <div class="mb-8 flex justify-center lg:hidden"><AppLogo /></div>
        <VCard
          class="border-line bg-card w-full rounded-3xl border p-6 shadow-[0_30px_80px_-50px_rgb(31_96_91/0.45)] sm:p-9"
          variant="flat"
        >
          <RouterView v-slot="{ Component, route }">
            <Transition
              mode="out-in"
              enter-active-class="transition duration-300 ease-out motion-reduce:transition-none"
              enter-from-class="translate-y-2 opacity-0"
            >
              <component :is="Component" :key="route.path" />
            </Transition>
          </RouterView>
        </VCard>
        <p class="text-ink-mute mt-7 flex items-center justify-center gap-2 text-xs">
          <ShieldCheck :size="15" /> Kết nối an toàn và bảo mật
        </p>
      </div>
    </section>
  </main>
</template>
