<script setup lang="ts">
import { ArrowUpRight, GraduationCap, ShieldCheck, Sparkles } from "@lucide/vue";
import AppLogo from "@/components/AppLogo.vue";
</script>

<template>
  <main class="auth-shell grid w-full lg:grid-cols-[1.02fr_1fr]">
    <section
      class="auth-aside relative hidden min-h-[100dvh] flex-col overflow-hidden p-12 lg:flex xl:p-18"
      aria-label="Giới thiệu hệ thống"
    >
      <div class="auth-aside-pattern" aria-hidden="true" />
      <div class="relative z-1 flex items-center gap-3">
        <span class="grid size-12 place-items-center rounded-2xl border border-white/20 bg-white/12"
          ><GraduationCap :size="26" :stroke-width="1.6"
        /></span>
        <div>
          <p class="text-base font-extrabold tracking-tight">Quản lý học tập.</p>
          <p class="text-[10px] font-bold tracking-[.2em] text-white/60">LEARNING MANAGEMENT</p>
        </div>
      </div>
      <div class="relative z-1 my-auto max-w-xl py-18">
        <span
          class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-white/10 px-4 py-2 text-[10px] font-bold tracking-[.17em] uppercase text-[#d9f2e7]"
          ><Sparkles :size="14" /> Không gian học tập số</span
        >
        <h2
          class="mt-8 text-[clamp(42px,4.1vw,70px)] leading-[1.13] font-extrabold tracking-[-.04em]"
        >
          Kết nối tri thức.<br /><span class="text-[#b4ddc3]">Kiến tạo tương lai.</span>
        </h2>
        <p class="mt-7 max-w-md text-sm leading-8 text-[#d1e5dd]">
          Một không gian thống nhất để quản lý đào tạo, đồng hành cùng giảng viên và sinh viên trên
          mỗi chặng đường học tập.
        </p>
        <div class="mt-12 flex items-center gap-3 text-xs text-[#daeee5]">
          <span class="grid size-10 place-items-center rounded-full border border-white/25"
            ><ShieldCheck :size="20" :stroke-width="1.6"
          /></span>
          Truy cập an toàn · Quản lý tập trung
        </div>
      </div>
      <div
        class="relative z-1 flex items-center justify-between border-t border-white/20 pt-7 text-[11px] text-white/60"
      >
        <span>© 2026 · Quản lý học tập</span
        ><span>Đồng hành cùng giáo dục <ArrowUpRight :size="13" class="ml-1 inline" /></span>
      </div>
    </section>
    <section
      class="flex min-h-[100dvh] flex-col items-center justify-center px-4 py-10 sm:px-8 lg:px-12"
      aria-label="Tài khoản"
    >
      <div class="w-full max-w-[450px]">
        <div class="mb-8 flex justify-center lg:justify-start"><AppLogo /></div>
        <v-card class="auth-card w-full" elevation="0"><slot /></v-card>
        <div
          class="mt-7 flex items-center justify-center gap-2 text-center text-[11px] text-ink-soft"
        >
          <ShieldCheck :size="15" /> Kết nối an toàn và bảo mật
        </div>
      </div>
    </section>
  </main>
</template>
