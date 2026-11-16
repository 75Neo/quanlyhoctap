<script setup lang="ts">
import { computed, ref, watch } from "vue";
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

import type { User } from "#shared/types/user";
import PasswordField from "@/components/PasswordField.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { assertOk } from "@/utils/api-errors";
import { confirmPasswordRules, newPasswordRules } from "@/utils/validation";

const MESSAGES = {
  404: "Không tìm thấy tài khoản.",
  409: "Không thể cập nhật mật khẩu. Vui lòng thử lại.",
};

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ account: User | null }>();
const emit = defineEmits<{ saved: [message: string] }>();

const titleId = "reset-password-title";
useReturnFocus(open);
const form = ref<VForm | null>(null);
const password = ref("");
const repeated = ref("");

const name = computed(() => props.account?.full_name ?? "");

const repeatedRules = confirmPasswordRules(password, "Vui lòng nhập lại mật khẩu.");

const reset = useAction(async (account: User) => {
  const { response } = await api.PUT("/auth/users/{user_id}/password", {
    params: { path: { user_id: account.id } },
    body: { new_password: password.value },
  });
  assertOk(response, MESSAGES);
  emit("saved", `Đã đặt lại mật khẩu cho ${account.full_name}.`);
  open.value = false;
});

watch(open, (value) => {
  if (!value) return;
  reset.error.value = undefined;
  password.value = "";
  repeated.value = "";
  form.value?.resetValidation();
});

async function onSubmit() {
  if (!props.account) return;
  const result = await form.value?.validate();
  if (result?.valid) await reset.run(props.account);
}
</script>

<template>
  <VDialog v-model="open" :aria-labelledby="titleId" max-width="520">
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VForm ref="form" @submit.prevent="onSubmit">
        <VCardTitle :id="titleId" class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          Đặt lại mật khẩu
        </VCardTitle>
        <VCardSubtitle v-if="name" class="text-ink-soft text-sm">
          Mật khẩu mới cho <strong class="text-ink font-bold">{{ name }}</strong>
        </VCardSubtitle>

        <VCardText class="flex flex-col gap-1 pt-5">
          <AppAlert v-if="reset.failure.value" class="mb-3" density="comfortable" type="error">
            {{ reset.failure.value }}
          </AppAlert>
          <PasswordField
            v-model="password"
            autocomplete="new-password"
            label="Mật khẩu mới"
            :rules="newPasswordRules"
          />
          <PasswordField
            v-model="repeated"
            autocomplete="new-password"
            label="Nhập lại mật khẩu mới"
            :rules="repeatedRules"
          />
          <p class="bg-canvas text-ink-soft rounded-lg px-3 py-2 text-xs">
            Người dùng sẽ phải đăng nhập lại trên mọi thiết bị.
          </p>
        </VCardText>

        <VCardActions class="gap-2 px-6 pb-5">
          <VSpacer />
          <AppButton :disabled="reset.pending.value" @click="open = false" tone="text"
            >Huỷ</AppButton
          >
          <AppButton :loading="reset.pending.value" type="submit" tone="primary">
            Đặt lại mật khẩu
          </AppButton>
        </VCardActions>
      </VForm>
    </VCard>
  </VDialog>
</template>
