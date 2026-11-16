<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { Inbox } from "@lucide/vue";

withDefaults(defineProps<{ title: string; description?: string; icon?: LucideIcon }>(), {
  icon: Inbox,
});
</script>

<template>
  <div role="status" class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center">
    <span class="bg-brand-50 text-brand-700 mb-2 grid size-16 place-items-center rounded-3xl">
      <component :is="icon" aria-hidden="true" :size="28" :stroke-width="1.5" />
    </span>
    <p class="text-ink text-base font-extrabold tracking-tight">{{ title }}</p>
    <p v-if="description" class="text-ink-soft max-w-prose text-sm leading-6">
      {{ description }}
    </p>
    <div v-if="$slots.action" class="mt-2">
      <slot name="action" />
    </div>
  </div>
</template>
