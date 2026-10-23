<script setup lang="ts">
import { KeyRound, ShieldCheck } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
import PageHeader from "@/components/PageHeader.vue";
import PasswordField from "@/components/PasswordField.vue";
import { useSessionStore } from "@/stores/session";
import { changedPasswordRules, confirmPasswordRules, currentPasswordRules } from "@/validation";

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

const newRules = changedPasswordRules(currentPassword);
const confirmRules = confirmPasswordRules(newPassword);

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
    <PageHeader description="Đổi mật khẩu dùng để đăng nhập vào hệ thống." title="Đổi mật khẩu" />

    <v-card class="surface-panel max-w-2xl p-6 sm:p-9" variant="flat">
      <div class="mb-7 flex items-center gap-4 border-b border-line pb-7">
        <span class="grid size-12 place-items-center rounded-2xl bg-[#e7f2ea] text-brand"
          ><ShieldCheck :size="24" :stroke-width="1.7"
        /></span>
        <div>
          <h2 class="text-base font-extrabold text-ink">Bảo mật tài khoản</h2>
          <p class="mt-1 text-xs leading-5 text-ink-soft">
            Chọn mật khẩu mạnh để bảo vệ thông tin cá nhân.
          </p>
        </div>
      </div>
      <v-alert v-if="failure" class="mb-4" density="comfortable" type="error" variant="tonal">
        {{ failure }}
      </v-alert>

      <v-form ref="form" class="flex flex-col gap-4" @submit.prevent="onSubmit">
        <PasswordField
          v-model="currentPassword"
          autocomplete="current-password"
          label="Mật khẩu hiện tại"
          :rules="currentPasswordRules"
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
