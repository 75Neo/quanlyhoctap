<script setup lang="ts">
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";
import { useId, watch } from "vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useReturnFocus } from "@/composables/useReturnFocus";

const open = defineModel<boolean>({ required: true });
const props = withDefaults(
  defineProps<{
    title: string;
    message: string;
    confirmLabel?: string;
    tone?: "primary" | "danger";
    action: () => Promise<unknown>;
  }>(),
  { confirmLabel: "Xác nhận", tone: "primary" },
);

const titleId = useId();
useReturnFocus(open);

const confirm = useAction(async () => {
  await props.action();
  open.value = false;
});

watch(open, (value) => {
  if (value) confirm.error.value = undefined;
});
</script>

<template>
  <VDialog
    v-model="open"
    :aria-labelledby="titleId"
    max-width="460"
    :persistent="confirm.pending.value"
  >
    <VCard class="rounded-3xl bg-card p-2 sm:p-3" variant="flat">
      <VCardTitle :id="titleId" class="pt-5 text-lg font-extrabold tracking-[-0.02em] text-ink">
        {{ title }}
      </VCardTitle>
      <VCardText class="flex flex-col gap-3 text-sm leading-6 text-ink-soft">
        <AppAlert v-if="confirm.failure.value" density="comfortable" type="error">
          {{ confirm.failure.value }}
        </AppAlert>
        <p>{{ message }}</p>
      </VCardText>
      <VCardActions class="gap-2 px-6 pb-5">
        <VSpacer />
        <AppButton :disabled="confirm.pending.value" @click="open = false" tone="text"
          >Huỷ</AppButton
        >
        <AppButton
          :class="tone === 'danger' ? 'bg-error text-on-error' : ''"
          :loading="confirm.pending.value"
          @click="confirm.run()"
          :tone="tone === 'danger' ? 'plain' : 'primary'"
        >
          {{ confirmLabel }}
        </AppButton>
      </VCardActions>
    </VCard>
  </VDialog>
</template>
