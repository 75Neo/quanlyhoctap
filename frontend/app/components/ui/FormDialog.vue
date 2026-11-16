<script setup lang="ts">
import { ref, useId, watch } from "vue";
import {
  VCard,
  VCardActions,
  VCardSubtitle,
  VCardText,
  VCardTitle,
} from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VForm } from "vuetify/components/VForm";
import { VSpacer } from "vuetify/components/VGrid";

import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useReturnFocus } from "@/composables/useReturnFocus";

const open = defineModel<boolean>({ required: true });
withDefaults(
  defineProps<{
    title: string;
    description?: string;
    submitLabel?: string;
    pending?: boolean;
    failure?: string | null;
    width?: number;
  }>(),
  { submitLabel: "Lưu", pending: false, failure: null, width: 600 },
);
const emit = defineEmits<{ submit: [] }>();

const titleId = useId();
const form = ref<VForm | null>(null);
useReturnFocus(open);

watch(open, (value) => {
  if (value) form.value?.resetValidation();
});

async function onSubmit() {
  const result = await form.value?.validate();
  if (result?.valid) emit("submit");
}
</script>

<template>
  <VDialog
    v-model="open"
    :aria-labelledby="titleId"
    :max-width="width"
    :persistent="pending"
    scrollable
  >
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VForm ref="form" class="flex min-h-0 flex-col" @submit.prevent="onSubmit">
        <VCardTitle :id="titleId" class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          {{ title }}
        </VCardTitle>
        <VCardSubtitle v-if="description" class="text-ink-soft text-sm whitespace-normal">
          {{ description }}
        </VCardSubtitle>
        <VCardText class="flex flex-col gap-1 pt-5">
          <AppAlert v-if="failure" class="mb-3" density="comfortable" type="error">
            {{ failure }}
          </AppAlert>
          <slot />
        </VCardText>
        <VCardActions class="gap-2 px-6 pb-5">
          <VSpacer />
          <AppButton :disabled="pending" @click="open = false" tone="text">Huỷ</AppButton>
          <AppButton :loading="pending" type="submit" tone="primary">{{ submitLabel }}</AppButton>
        </VCardActions>
      </VForm>
    </VCard>
  </VDialog>
</template>
