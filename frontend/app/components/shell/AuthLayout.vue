<script setup lang="ts">
import { BookOpenCheck, CalendarClock } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";
import { VList, VListItem } from "vuetify/components/VList";

import AppLogo from "@/components/AppLogo.vue";
</script>

<template>
  <main class="bg-canvas grid min-h-dvh w-full md:grid-cols-[2fr_3fr] lg:grid-cols-2">
    <section
      aria-label="Giới thiệu hệ thống"
      class="bg-brand-900 hidden flex-col px-8 py-10 text-white md:flex lg:px-14 xl:px-20"
    >
      <AppLogo inverted />

      <div class="my-auto max-w-md py-12">
        <p class="text-3xl leading-tight font-bold tracking-tight lg:text-4xl">
          Cổng quản lý học tập
        </p>
        <p class="text-brand-100 mt-4 max-w-sm text-sm leading-relaxed lg:text-base">
          Dành cho sinh viên, giảng viên và cán bộ quản lý đào tạo.
        </p>
        <VList class="mt-8 bg-transparent p-0 text-white" tabindex="-1">
          <VListItem class="border-t border-white/20 px-0 py-3" :link="false">
            <template #prepend>
              <BookOpenCheck aria-hidden="true" class="text-brand-200 mr-3 size-5 shrink-0" />
            </template>
            Chương trình đào tạo
          </VListItem>
          <VListItem class="border-y border-white/20 px-0 py-3" :link="false">
            <template #prepend>
              <CalendarClock aria-hidden="true" class="text-brand-200 mr-3 size-5 shrink-0" />
            </template>
            Lịch học, lịch thi
          </VListItem>
        </VList>
      </div>

      <p class="text-brand-100 text-xs">© 2026 · Quản lý học tập</p>
    </section>

    <section
      aria-label="Tài khoản"
      class="flex min-w-0 flex-col items-center justify-center px-4 py-8 sm:px-8 lg:px-12"
    >
      <div class="w-full max-w-md">
        <div class="text-ink mb-6 flex items-center gap-3 font-bold md:hidden">
          <AppLogo compact />
          <span aria-hidden="true">Quản lý học tập</span>
        </div>
        <VCard
          class="border-line bg-card [&_.v-alert\_\_content]:text-ink w-full rounded-2xl border p-5 sm:p-8 [&_.v-field:not(:hover,:focus-within,.v-field--error,.v-field--disabled)_.v-field\_\_outline]:[--v-field-border-opacity:0.6]"
          variant="flat"
        >
          <Transition
            mode="out-in"
            enter-active-class="motion-safe:transition-opacity motion-safe:duration-150"
            enter-from-class="motion-safe:opacity-0"
          >
            <slot />
          </Transition>
        </VCard>
      </div>
    </section>
  </main>
</template>
