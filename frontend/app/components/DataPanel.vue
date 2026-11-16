<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";

defineProps<{ title: string; subtitle?: string; icon: LucideIcon }>();
</script>

<template>
  <VCard
    class="border-line bg-card overflow-hidden rounded-3xl border shadow-[0_24px_60px_-48px_rgb(31_96_91/0.45)]"
    variant="flat"
  >
    <div
      class="border-line flex flex-wrap items-center justify-between gap-4 border-b px-5 py-5 sm:px-7"
    >
      <div class="flex min-w-0 items-center gap-3">
        <span
          class="bg-brand-50 text-brand-700 grid size-11 shrink-0 place-items-center rounded-2xl"
        >
          <component :is="icon" aria-hidden="true" :size="19" :stroke-width="1.8" />
        </span>
        <div class="min-w-0">
          <p class="text-ink truncate text-sm font-extrabold">{{ title }}</p>
          <p v-if="subtitle" class="text-ink-mute mt-0.5 text-xs">{{ subtitle }}</p>
        </div>
      </div>
      <div v-if="$slots.actions" class="flex flex-wrap items-center gap-2">
        <slot name="actions" />
      </div>
    </div>
    <slot />
  </VCard>
</template>
