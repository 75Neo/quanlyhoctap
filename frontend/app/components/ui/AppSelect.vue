<script setup lang="ts">
import { ChevronDown, X } from "@lucide/vue";
import { VAutocomplete } from "vuetify/components/VAutocomplete";
import { VSelect } from "vuetify/components/VSelect";

defineOptions({ inheritAttrs: false });
withDefaults(defineProps<{ searchable?: boolean; clearable?: boolean }>(), {
  searchable: false,
  clearable: false,
});
</script>

<template>
  <component
    :is="searchable ? VAutocomplete : VSelect"
    v-bind="$attrs"
    :clear-icon="X"
    :clearable="clearable"
    color="primary"
    density="comfortable"
    :menu-icon="ChevronDown"
    no-data-text="Không có lựa chọn phù hợp"
    rounded="lg"
    variant="outlined"
  />
</template>
