<script setup lang="ts">
import { VCard } from "vuetify/components/VCard";
import type { LucideIcon } from "@lucide/vue";

defineProps<{ title: string; subtitle?: string; icon: LucideIcon }>();
</script>

<template>
  <VCard
    class="overflow-hidden rounded-3xl border border-line bg-card shadow-[0_24px_60px_-48px_rgb(31_96_91/0.45)]"
    variant="flat"
  >
    <div
      class="flex flex-wrap items-center justify-between gap-4 border-b border-line px-5 py-5 sm:px-7"
    >
      <div class="flex min-w-0 items-center gap-3">
        <span
          class="grid size-11 shrink-0 place-items-center rounded-2xl bg-brand-50 text-brand-700"
        >
          <component :is="icon" aria-hidden="true" :size="19" :stroke-width="1.8" />
        </span>
        <div class="min-w-0">
          <p class="truncate text-sm font-extrabold text-ink">{{ title }}</p>
          <p v-if="subtitle" class="mt-0.5 text-xs text-ink-mute">{{ subtitle }}</p>
        </div>
      </div>
      <div v-if="$slots.actions" class="flex flex-wrap items-center gap-2">
        <slot name="actions" />
      </div>
    </div>
    <slot />
  </VCard>
</template>
