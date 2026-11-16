<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { ArrowUpRight } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";
import { VCol, VRow } from "vuetify/components/VGrid";

defineProps<{
  title: string;
  tools: { title: string; description: string; to: string; icon: LucideIcon; label: string }[];
}>();
</script>

<template>
  <section>
    <h2 class="text-ink mb-4 text-xl font-extrabold tracking-[-0.03em]">{{ title }}</h2>
    <VRow dense>
      <VCol v-for="tool in tools" :key="tool.to" cols="12" md="6" lg="4">
        <VCard
          class="group border-line bg-card flex h-full items-start gap-4 rounded-3xl border p-5 transition-shadow duration-300 hover:shadow-[0_24px_60px_-40px_rgb(31_96_91/0.5)]"
          :to="tool.to"
          variant="flat"
        >
          <span
            class="bg-brand-50 text-brand-700 grid size-11 shrink-0 place-items-center rounded-2xl"
          >
            <component :is="tool.icon" aria-hidden="true" :size="21" :stroke-width="1.6" />
          </span>
          <div class="min-w-0 flex-1">
            <p class="text-brand-500 text-[10px] font-extrabold tracking-[0.16em] uppercase">
              {{ tool.label }}
            </p>
            <h3 class="text-ink mt-0.5 text-base font-extrabold tracking-[-0.02em]">
              {{ tool.title }}
            </h3>
            <p class="text-ink-soft mt-1 text-[13px] leading-5">{{ tool.description }}</p>
          </div>
          <ArrowUpRight
            aria-hidden="true"
            class="text-ink-mute shrink-0 transition-transform duration-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 motion-reduce:transition-none"
            :size="18"
          />
        </VCard>
      </VCol>
    </VRow>
  </section>
</template>
