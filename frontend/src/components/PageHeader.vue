<script setup lang="ts">
defineProps<{ title: string; description?: string }>();
</script>

<template>
  <header class="mb-8 flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
    <div class="min-w-0">
      <span class="eyebrow mb-3">Hệ thống / Không gian quản lý</span>
      <h1 class="page-title">{{ title }}</h1>
      <p v-if="description" class="page-description mt-3 max-w-2xl">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </header>
</template>
