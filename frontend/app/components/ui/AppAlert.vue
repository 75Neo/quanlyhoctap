<script setup lang="ts">
import { CircleAlert, CircleCheck, Info, TriangleAlert, X } from "@lucide/vue";
import { computed } from "vue";
import { VAlert } from "vuetify/components/VAlert";

const props = defineProps<{ type: "success" | "info" | "warning" | "error" }>();

const icon = computed(
  () =>
    ({ success: CircleCheck, info: Info, warning: TriangleAlert, error: CircleAlert })[props.type],
);
const toneClass = computed(
  () =>
    ({
      success: "text-success",
      info: "text-info",
      warning: "text-warning",
      error: "text-error",
    })[props.type],
);
</script>

<template>
  <VAlert
    :class="['rounded-control text-sm', toneClass]"
    :close-icon="X"
    :icon="icon"
    variant="tonal"
  >
    <slot />
  </VAlert>
</template>
