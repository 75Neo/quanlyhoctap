<script setup lang="ts">
import { ArrowLeft, MailCheck, Mail, Send } from "@lucide/vue";
import { ref } from "vue";
import { VForm } from "vuetify/components/VForm";
import { VTextField } from "vuetify/components/VTextField";

import AppEyebrow from "@/components/AppEyebrow.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { api } from "@/utils/api";
import { assertOk } from "@/utils/api-errors";
import { emailRules } from "@/utils/validation";

definePage({ meta: { title: "Khôi phục mật khẩu" } });

const form = ref<VForm | null>(null);
const email = ref("");
const sent = ref(false);

const request = useAction(async () => {
  const { response } = await api.POST("/auth/forgot-password", {
    body: { email: email.value.trim() },
  });
  assertOk(response);
  sent.value = true;
});

async function onSubmit() {
  const result = await form.value?.validate();
  if (result?.valid) await request.run();
}
</script>

<template>
  <div>
    <AppEyebrow>Bảo mật tài khoản</AppEyebrow>
    <h1 class="text-ink mt-3 text-3xl font-extrabold tracking-[-0.05em]">Khôi phục mật khẩu</h1>
    <p class="text-ink-soft mt-2 text-sm leading-7">
      Gửi yêu cầu đến quản trị viên. Sau khi xác minh, quản trị viên sẽ gửi liên kết đặt lại mật
      khẩu qua email chính thức của trường.
    </p>

    <div
      v-if="sent"
      class="border-success/20 bg-success/5 mt-6 flex gap-4 rounded-2xl border p-5"
      role="status"
    >
      <MailCheck aria-hidden="true" class="text-success shrink-0" :size="24" />
      <p class="text-ink-soft text-sm leading-6">
        Nếu email thuộc một tài khoản hợp lệ, yêu cầu đã được ghi nhận. Vui lòng chờ quản trị viên
        liên hệ qua email của trường.
      </p>
    </div>
    <AppAlert v-if="request.failure.value" class="mt-5" type="error">
      {{ request.failure.value }}
    </AppAlert>

    <VForm v-if="!sent" ref="form" class="mt-7 flex flex-col gap-3" @submit.prevent="onSubmit">
      <VTextField
        v-model="email"
        autocomplete="username"
        label="Email"
        :prepend-inner-icon="Mail"
        :rules="emailRules"
        type="email"
        color="primary"
        density="comfortable"
        rounded="lg"
        variant="outlined"
      />
      <AppButton
        block
        :loading="request.pending.value"
        :prepend-icon="Send"
        size="large"
        type="submit"
        tone="primary"
      >
        Gửi yêu cầu khôi phục
      </AppButton>
    </VForm>

    <RouterLink
      class="text-brand mt-7 flex items-center justify-center gap-1 rounded text-sm font-semibold hover:underline"
      to="/login"
    >
      <ArrowLeft aria-hidden="true" class="size-4" /> Về trang đăng nhập
    </RouterLink>
  </div>
</template>
