<script setup lang="ts">
import { KeyRound } from "@lucide/vue";
import { ref } from "vue";
import PageHeader from "@/components/PageHeader.vue";
import PasswordField from "@/components/PasswordField.vue";

const currentPassword = ref("");
const newPassword = ref("");
const confirmPassword = ref("");

/**
 * No API to call: the backend auth router is still empty. When
 * `POST /api/auth/change-password` exists, this becomes the request and the
 * confirmation below should only show after it resolves.
 */
const backendMissing = ref(false);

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

function onSubmit() {
  backendMissing.value = true;
}
</script>

<template>
  <div>
    <PageHeader
      description="Đổi mật khẩu dùng để đăng nhập vào hệ thống."
      title="Đổi mật khẩu"
    />

    <v-card class="max-w-xl p-6">
      <v-alert class="mb-4" density="comfortable" type="info" variant="tonal">
        Chưa có API <code>POST /api/auth/change-password</code> để gửi yêu cầu.
      </v-alert>

      <form class="flex flex-col gap-4" novalidate @submit.prevent="onSubmit">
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
          <v-btn color="primary" :prepend-icon="KeyRound" type="submit" variant="flat">
            Đổi mật khẩu
          </v-btn>
        </div>
      </form>

      <p v-if="backendMissing" class="mt-4 text-sm text-ink-soft" role="status">
        Yêu cầu chưa được gửi đi vì backend chưa sẵn sàng.
      </p>
    </v-card>
  </div>
</template>
