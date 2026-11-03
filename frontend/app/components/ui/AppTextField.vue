<script setup lang="ts">
import { X } from "@lucide/vue";
import { VTextField } from "vuetify/components/VTextField";

defineOptions({ inheritAttrs: false });
</script>

<template>
  <VTextField
    v-bind="$attrs"
    :clear-icon="X"
    color="primary"
    density="comfortable"
    rounded="lg"
    variant="outlined"
  />
</template>
