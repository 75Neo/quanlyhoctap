<script setup lang="ts">
import { KeyRound } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
import PageHeader from "@/components/PageHeader.vue";
import PasswordField from "@/components/PasswordField.vue";
import { useSessionStore } from "@/stores/session";

definePage({ meta: { title: "Đổi mật khẩu" } });

const CHANGE_MESSAGES = {
  401: "Mật khẩu hiện tại không đúng.",
  409: "Không thể cập nhật mật khẩu. Vui lòng thử lại.",
};

const router = useRouter();
const session = useSessionStore();

const form = ref<VForm | null>(null);
const currentPassword = ref("");
const newPassword = ref("");
const confirmPassword = ref("");
const pending = ref(false);
const failure = ref<string | null>(null);

const currentRules = [(value: string) => Boolean(value) || "Vui lòng nhập mật khẩu hiện tại."];

const newRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập mật khẩu mới.",
  (value: string) => value.length >= 12 || "Mật khẩu phải có ít nhất 12 ký tự.",
  (value: string) => value !== currentPassword.value || "Mật khẩu mới phải khác mật khẩu hiện tại.",
];

const confirmRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập lại mật khẩu mới.",
  (value: string) => value === newPassword.value || "Mật khẩu nhập lại không khớp.",
];

async function onSubmit() {
  if (!form.value) return;

  const { valid } = await form.value.validate();
  if (!valid) return;

  pending.value = true;
  failure.value = null;
  try {
    const { response } = await api.POST("/auth/change-password", {
      body: {
        current_password: currentPassword.value,
        new_password: newPassword.value,
      },
    });
    assertOk(response, CHANGE_MESSAGES);

    // The API revokes every session once the password changes, so this one is over too.
    session.clear();
    await router.push({ path: "/login", query: { changed: "1" } });
  } catch (error) {
    failure.value = describeFailure(error);
    pending.value = false;
  }
}
</script>

<template>
  <div>
    <PageHeader
      description="Đổi mật khẩu dùng để đăng nhập vào hệ thống."
      title="Đổi mật khẩu"
    />

    <v-card class="max-w-xl p-6">
      <v-alert
        v-if="failure"
        class="mb-4"
        density="comfortable"
        type="error"
        variant="tonal"
      >
        {{ failure }}
      </v-alert>

      <v-form ref="form" class="flex flex-col gap-4" @submit.prevent="onSubmit">
        <PasswordField
          v-model="currentPassword"
          autocomplete="current-password"
          label="Mật khẩu hiện tại"
          :rules="currentRules"
        />

        <PasswordField
          v-model="newPassword"
          autocomplete="new-password"
          label="Mật khẩu mới"
          :rules="newRules"
        />

        <PasswordField
          v-model="confirmPassword"
          autocomplete="new-password"
          label="Nhập lại mật khẩu mới"
          :rules="confirmRules"
        />

        <p class="text-xs text-ink-soft">Mật khẩu mới cần tối thiểu 12 ký tự.</p>

        <div class="flex justify-end">
          <v-btn
            color="primary"
            :loading="pending"
            :prepend-icon="KeyRound"
            type="submit"
            variant="flat"
          >
            Đổi mật khẩu
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </div>
</template>
