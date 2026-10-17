<script setup lang="ts">
import { Eye, EyeOff, Lock } from "@lucide/vue";
import { ref } from "vue";

/**
 * The reveal toggle is a real button in the `append-inner` slot, not Vuetify's
 * `append-inner-icon`, which renders a non-focusable <i> (WCAG 2.1.1).
 */
const model = defineModel<string>({ required: true });

defineProps<{
  label: string;
  /** An `autocomplete` token, e.g. `current-password` or `new-password`. */
  autocomplete: string;
  rules?: ((value: string) => boolean | string)[];
}>();

const visible = ref(false);
</script>

<template>
  <v-text-field
    v-model="model"
    :autocomplete="autocomplete"
    :label="label"
    :prepend-inner-icon="Lock"
    :rules="rules"
    :type="visible ? 'text' : 'password'"
  >
    <template #append-inner>
      <v-btn
        :aria-label="visible ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'"
        :aria-pressed="visible"
        density="comfortable"
        :icon="visible ? EyeOff : Eye"
        variant="text"
        @click="visible = !visible"
      />
    </template>
  </v-text-field>
</template>
