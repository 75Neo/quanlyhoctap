<script setup lang="ts">
import { GraduationCap } from "@lucide/vue";

withDefaults(defineProps<{ inverted?: boolean; compact?: boolean }>(), {
  inverted: false,
  compact: false,
});
</script>

<template>
  <span class="inline-flex items-center gap-3">
    <span
      aria-hidden="true"
      class="grid size-10 shrink-0 place-items-center rounded-2xl"
      :class="
        inverted ? 'border border-white/20 bg-white/10 text-white' : 'bg-brand text-white shadow-sm'
      "
    >
      <GraduationCap class="size-6" :stroke-width="1.7" />
    </span>
    <span v-if="!compact" aria-hidden="true" class="hidden min-w-0 sm:block">
      <span
        class="block truncate text-[15px] leading-tight font-extrabold tracking-tight"
        :class="inverted ? 'text-white' : 'text-ink'"
      >
        Quản lý học tập<span :class="inverted ? 'text-brand-200' : 'text-brand'">.</span>
      </span>
      <span
        class="mt-0.5 block text-[10px] font-bold tracking-[0.18em] uppercase"
        :class="inverted ? 'text-white/60' : 'text-ink-mute'"
      >
        Cổng quản lý đào tạo
      </span>
    </span>
    <span class="sr-only">Hệ thống quản lý học tập</span>
  </span>
</template>
