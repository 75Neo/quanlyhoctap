<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
import PasswordField from "@/components/PasswordField.vue";
import { useReturnFocus } from "@/composables/useReturnFocus";
import type { User } from "@/types/user";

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
const pending = ref(false);
const failure = ref<string | null>(null);

const name = computed(() => props.account?.full_name ?? "");

const passwordRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập mật khẩu mới.",
  (value: string) => value.length >= 12 || "Mật khẩu phải có ít nhất 12 ký tự.",
];

const repeatedRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập lại mật khẩu.",
  (value: string) => value === password.value || "Mật khẩu nhập lại không khớp.",
];

watch(open, (value) => {
  if (!value) return;
  failure.value = null;
  password.value = "";
  repeated.value = "";
  form.value?.resetValidation();
});

async function onSubmit() {
  if (!form.value || !props.account) return;

  const { valid } = await form.value.validate();
  if (!valid) return;

  pending.value = true;
  failure.value = null;
  try {
    const { response } = await api.PUT("/auth/users/{user_id}/password", {
      params: { path: { user_id: props.account.id } },
      body: { new_password: password.value },
    });
    assertOk(response, MESSAGES);
    emit("saved", `Đã đặt lại mật khẩu cho ${name.value}.`);
    open.value = false;
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <v-dialog v-model="open" :aria-labelledby="titleId" max-width="520">
    <v-card>
      <v-form ref="form" @submit.prevent="onSubmit">
        <v-card-title :id="titleId" class="text-base font-bold">Đặt lại mật khẩu</v-card-title>

        <v-card-text class="flex flex-col gap-1">
          <p v-if="name" class="mb-3 text-sm text-ink-soft">
            Mật khẩu mới cho <strong class="font-semibold text-ink">{{ name }}</strong>.
          </p>

          <v-alert
            v-if="failure"
            class="mb-3"
            density="comfortable"
            type="error"
            variant="tonal"
          >
            {{ failure }}
          </v-alert>

          <PasswordField
            v-model="password"
            autocomplete="new-password"
            label="Mật khẩu mới"
            :rules="passwordRules"
          />
          <PasswordField
            v-model="repeated"
            autocomplete="new-password"
            label="Nhập lại mật khẩu mới"
            :rules="repeatedRules"
          />

          <p class="text-xs text-ink-soft">
            Người dùng sẽ phải đăng nhập lại trên mọi thiết bị.
          </p>
        </v-card-text>

        <v-card-actions class="px-6 pb-4">
          <v-spacer />
          <v-btn :disabled="pending" variant="text" @click="open = false">Huỷ</v-btn>
          <v-btn color="primary" :loading="pending" type="submit" variant="flat">
            Đặt lại mật khẩu
          </v-btn>
        </v-card-actions>
      </v-form>
    </v-card>
  </v-dialog>
</template>
