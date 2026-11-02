<script setup lang="ts">
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { VCard } from "vuetify/components/VCard";
import { VForm } from "vuetify/components/VForm";
import { CheckCircle2, KeyRound, ShieldCheck } from "@lucide/vue";
import { ref } from "vue";
import { useRouter } from "vue-router";
import PageHeader from "@/components/PageHeader.vue";
import PasswordField from "@/components/PasswordField.vue";
import { useAction } from "@/composables/useAction";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { assertOk } from "@/utils/api-errors";
import {
  changedPasswordRules,
  confirmPasswordRules,
  currentPasswordRules,
} from "@/utils/validation";

definePage({ meta: { title: "Đổi mật khẩu" } });

const tips = [
  "Tối thiểu 12 ký tự, càng dài càng an toàn.",
  "Không dùng lại mật khẩu của dịch vụ khác.",
  "Mọi phiên đăng nhập sẽ kết thúc sau khi đổi.",
];

const router = useRouter();
const session = useSessionStore();

const form = ref<VForm | null>(null);
const currentPassword = ref("");
const newPassword = ref("");
const confirmPassword = ref("");

const newRules = changedPasswordRules(currentPassword);
const confirmRules = confirmPasswordRules(newPassword);

const change = useAction(async () => {
  const { response } = await api.POST("/auth/change-password", {
    body: { current_password: currentPassword.value, new_password: newPassword.value },
  });
  assertOk(response, {
    401: "Mật khẩu hiện tại không đúng.",
    409: "Không thể cập nhật mật khẩu. Vui lòng thử lại.",
  });
  session.clear();
  await router.push({ path: "/login", query: { changed: "1" } });
});

async function onSubmit() {
  const result = await form.value?.validate();
  if (result?.valid) await change.run();
}
</script>

<template>
  <div>
    <PageHeader
      description="Đổi mật khẩu dùng để đăng nhập vào hệ thống."
      eyebrow="Tài khoản cá nhân"
      title="Đổi mật khẩu"
    />

    <div class="grid gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
      <VCard class="rounded-3xl border border-line bg-card p-6 sm:p-9" variant="flat">
        <div class="mb-7 flex items-center gap-4 border-b border-line pb-7">
          <span class="grid size-12 place-items-center rounded-2xl bg-brand-50 text-brand-700">
            <ShieldCheck :size="24" :stroke-width="1.7" />
          </span>
          <div>
            <h2 class="text-base font-extrabold text-ink">Bảo mật tài khoản</h2>
            <p class="mt-1 text-xs leading-5 text-ink-soft">
              Chọn mật khẩu mạnh để bảo vệ thông tin cá nhân.
            </p>
          </div>
        </div>

        <AppAlert v-if="change.failure.value" class="mb-5" density="comfortable" type="error">
          {{ change.failure.value }}
        </AppAlert>

        <VForm ref="form" class="flex flex-col gap-2" @submit.prevent="onSubmit">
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
          <div class="mt-3 flex justify-end">
            <AppButton
              :loading="change.pending.value"
              :prepend-icon="KeyRound"
              size="large"
              type="submit"
              tone="primary"
            >
              Đổi mật khẩu
            </AppButton>
          </div>
        </VForm>
      </VCard>

      <aside class="h-fit rounded-3xl border border-line bg-brand-50 p-6">
        <p class="text-sm font-extrabold text-brand-900">Gợi ý mật khẩu an toàn</p>
        <ul class="mt-4 grid gap-3">
          <li v-for="tip in tips" :key="tip" class="flex gap-3 text-sm leading-6 text-ink-soft">
            <CheckCircle2 aria-hidden="true" class="mt-0.5 shrink-0 text-brand" :size="18" />
            {{ tip }}
          </li>
        </ul>
      </aside>
    </div>
  </div>
</template>
