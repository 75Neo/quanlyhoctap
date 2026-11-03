<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{ href?: string }>();
const external = computed(() => /^https?:\/\//i.test(props.href ?? ""));
</script>

<template>
  <a
    :href="href"
    :rel="external ? 'noopener noreferrer' : undefined"
    :target="external ? '_blank' : undefined"
  >
    <slot />
  </a>
</template>
