<script setup lang="ts">
import { computed } from "vue";
import { VBtn } from "vuetify/components/VBtn";

const props = withDefaults(
  defineProps<{ tone?: "primary" | "tonal" | "text" | "plain" | "danger" }>(),
  { tone: "text" },
);

const variant = computed(() => {
  if (props.tone === "tonal") return "tonal";
  if (props.tone === "text" || props.tone === "danger") return "text";
  return "flat";
});

const toneClass = computed(
  () =>
    ({
      primary: "bg-primary text-on-primary",
      tonal: "text-primary",
      text: "text-ink",
      plain: "",
      danger: "text-error",
    })[props.tone],
);
</script>

<template>
  <VBtn
    :class="[
      'rounded-control font-bold tracking-tight normal-case active:scale-[0.98] motion-safe:transition-transform',
      toneClass,
    ]"
    :elevation="0"
    :variant="variant"
  >
    <template v-if="$slots.default" #default><slot /></template>
  </VBtn>
</template>
