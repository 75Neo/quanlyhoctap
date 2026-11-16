<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";
import { VCol, VRow } from "vuetify/components/VGrid";

defineProps<{
  stats: { label: string; value: string | number; hint?: string; icon: LucideIcon; to?: string }[];
}>();
</script>

<template>
  <VRow dense>
    <VCol v-for="stat in stats" :key="stat.label" cols="6" lg="3">
      <VCard
        class="border-line bg-card h-full rounded-3xl border p-5 transition-shadow hover:shadow-[0_16px_40px_-32px_rgb(31_96_91/0.5)]"
        :to="stat.to"
        variant="flat"
      >
        <div class="flex items-start justify-between gap-3">
          <p class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
            {{ stat.label }}
          </p>
          <span
            class="bg-brand-50 text-brand-700 grid size-9 shrink-0 place-items-center rounded-xl"
          >
            <component :is="stat.icon" aria-hidden="true" :size="17" :stroke-width="1.8" />
          </span>
        </div>
        <p class="text-ink mt-1 text-3xl font-extrabold tracking-tight">{{ stat.value }}</p>
        <p class="text-ink-mute mt-1 min-h-4 text-xs">{{ stat.hint }}</p>
      </VCard>
    </VCol>
  </VRow>
</template>
