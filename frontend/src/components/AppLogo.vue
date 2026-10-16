<script setup lang="ts">
import { GraduationCap } from "@lucide/vue";
</script>

<template>
  <!--
    The wordmark is hidden below `sm` but `aria-hidden`, and the brand name is
    always exposed through the visually hidden span: that gives the surrounding
    link one stable accessible name that matches the visible text.
  -->
  <span class="inline-flex items-center gap-3">
    <span
      aria-hidden="true"
      class="inline-flex size-10 shrink-0 items-center justify-center rounded-xl bg-brand text-white"
    >
      <GraduationCap class="size-6" />
    </span>

    <span aria-hidden="true" class="hidden min-w-0 sm:block">
      <span class="block truncate text-sm font-bold leading-tight text-ink sm:text-base">
        Hệ thống quản lý học tập
      </span>
      <span class="block text-xs font-semibold uppercase tracking-wider text-ink-soft">
        Đào tạo &amp; quản lý
      </span>
    </span>

    <span class="sr-only">Hệ thống quản lý học tập</span>
  </span>
</template>
