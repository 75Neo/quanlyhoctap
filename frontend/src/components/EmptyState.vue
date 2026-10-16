<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { Inbox } from "@lucide/vue";

withDefaults(defineProps<{ title: string; description?: string; icon?: LucideIcon }>(), {
  icon: Inbox,
});
</script>

<template>
  <div role="status" class="flex flex-col items-center justify-center gap-3 px-6 py-12 text-center">
    <component :is="icon" aria-hidden="true" class="size-10 text-ink-soft" />
    <p class="text-base font-semibold text-ink">{{ title }}</p>
    <p v-if="description" class="max-w-prose text-sm text-ink-soft">{{ description }}</p>
    <div v-if="$slots.action" class="mt-1">
      <slot name="action" />
    </div>
  </div>
</template>
