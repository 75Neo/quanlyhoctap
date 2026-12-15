<script setup lang="ts">
import { Eye, EyeOff, Lock } from "@lucide/vue";
import { useToggle } from "@vueuse/core";
import { VTextField } from "vuetify/components/VTextField";

import AppButton from "@/components/ui/AppButton.vue";

const model = defineModel<string>({ required: true });

defineProps<{
  label: string;
  autocomplete: string;
  rules?: ((value: string) => boolean | string)[];
}>();

const [visible, toggle] = useToggle(false);
</script>

<template>
  <VTextField
    v-model="model"
    :autocomplete="autocomplete"
    :label="label"
    :prepend-inner-icon="Lock"
    :rules="rules"
    :type="visible ? 'text' : 'password'"
    color="primary"
    density="comfortable"
    rounded="lg"
    variant="outlined"
  >
    <template #append-inner>
      <AppButton
        :aria-label="visible ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'"
        :aria-pressed="visible"
        class="focus-visible:outline-primary min-h-11 min-w-11 focus-visible:outline-2"
        density="comfortable"
        :icon="visible ? EyeOff : Eye"
        size="small"
        type="button"
        @click="toggle()"
        tone="text"
      />
    </template>
  </VTextField>
</template>
