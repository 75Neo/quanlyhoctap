<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { Inbox } from "@lucide/vue";

withDefaults(defineProps<{ title: string; description?: string; icon?: LucideIcon }>(), {
  icon: Inbox,
});
</script>

<template>
  <div role="status" class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center">
    <span class="mb-2 grid size-17 place-items-center rounded-[22px] bg-[#eef4ef]"
      ><component :is="icon" aria-hidden="true" :size="28" :stroke-width="1.5" class="text-brand"
    /></span>
    <p class="text-base font-extrabold tracking-tight text-ink">{{ title }}</p>
    <p v-if="description" class="max-w-prose text-[13px] leading-6 text-ink-soft">
      {{ description }}
    </p>
    <div v-if="$slots.action" class="mt-1">
      <slot name="action" />
    </div>
  </div>
</template>
