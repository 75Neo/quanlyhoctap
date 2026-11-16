<script setup lang="ts">
import AppEyebrow from "@/components/AppEyebrow.vue";

withDefaults(defineProps<{ title: string; description?: string; eyebrow?: string }>(), {
  eyebrow: "Không gian quản lý",
});
</script>

<template>
  <header class="mb-8 flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
    <div class="min-w-0">
      <AppEyebrow>{{ eyebrow }}</AppEyebrow>
      <h1
        class="text-ink mt-3 text-3xl leading-tight font-extrabold tracking-[-0.035em] md:text-4xl"
      >
        {{ title }}
      </h1>
      <p v-if="description" class="text-ink-soft mt-3 max-w-2xl text-sm leading-7">
        {{ description }}
      </p>
    </div>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </header>
</template>
