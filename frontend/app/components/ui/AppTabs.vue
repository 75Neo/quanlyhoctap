<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { ChevronLeft, ChevronRight } from "@lucide/vue";
import { VTab, VTabs } from "vuetify/components/VTabs";

const tab = defineModel<string>({ required: true });
defineProps<{ tabs: { value: string; title: string; icon: LucideIcon }[] }>();
</script>

<template>
  <VTabs
    v-model="tab"
    class="mb-6 border-b border-line"
    color="primary"
    density="comfortable"
    :next-icon="ChevronRight"
    :prev-icon="ChevronLeft"
    show-arrows
  >
    <VTab
      v-for="item in tabs"
      :key="item.value"
      class="text-[13px] font-bold tracking-normal normal-case"
      :value="item.value"
    >
      <component :is="item.icon" aria-hidden="true" class="mr-2" :size="16" />
      {{ item.title }}
    </VTab>
  </VTabs>
</template>
