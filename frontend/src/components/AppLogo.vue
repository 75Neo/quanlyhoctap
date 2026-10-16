<script setup lang="ts">
import { GraduationCap } from "@lucide/vue";

withDefaults(defineProps<{ showName?: boolean }>(), { showName: true });
</script>

<template>
  <span class="inline-flex items-center gap-3">
    <span
      aria-hidden="true"
      class="inline-flex size-10 shrink-0 items-center justify-center rounded-xl bg-brand text-white"
    >
      <GraduationCap class="size-6" />
    </span>
    <span v-if="showName" class="min-w-0">
      <span class="block truncate text-sm font-bold leading-tight text-ink sm:text-base">
        Hệ thống quản lý học tập
      </span>
      <span class="block text-xs font-semibold uppercase tracking-wider text-ink-soft">
        Đào tạo &amp; quản lý
      </span>
    </span>
  </span>
</template>
