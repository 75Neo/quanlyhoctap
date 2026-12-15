<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import { Inbox } from "@lucide/vue";
import { VSkeletonLoader } from "vuetify/components/VSkeletonLoader";

withDefaults(
  defineProps<{ title: string; description?: string; icon?: LucideIcon; loading?: boolean }>(),
  { icon: Inbox, loading: false },
);
</script>

<template>
  <div role="status" class="relative">
    <span v-if="loading" class="sr-only">Đang tải dữ liệu</span>
    <div
      v-if="loading"
      aria-hidden="true"
      class="pointer-events-none absolute inset-0 grid place-items-center px-6"
    >
      <VSkeletonLoader
        boilerplate
        class="w-full max-w-56 bg-transparent"
        :type="description ? 'heading, sentences' : 'heading'"
      />
    </div>
    <div
      class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center"
      :class="{ invisible: loading }"
    >
      <span class="bg-brand-50 text-brand-700 mb-2 grid size-16 place-items-center rounded-3xl">
        <component :is="icon" aria-hidden="true" :size="28" :stroke-width="1.5" />
      </span>
      <p class="text-ink text-base font-extrabold tracking-tight">{{ title }}</p>
      <p v-if="description" class="text-ink-soft max-w-64 text-sm leading-6 sm:max-w-prose">
        {{ description }}
      </p>
      <div v-if="$slots.action" class="mt-2">
        <slot name="action" />
      </div>
    </div>
  </div>
</template>
