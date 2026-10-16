<script setup lang="ts">
/**
 * The single `<h1>` of a page. Only one instance may render per route.
 */
defineProps<{ title: string; description?: string }>();
</script>

<template>
  <header class="mb-6 flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
    <div class="min-w-0">
      <h1 class="text-xl font-bold tracking-tight text-ink sm:text-2xl">{{ title }}</h1>
      <p v-if="description" class="mt-1 text-sm text-ink-soft">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </header>
</template>
