<script setup lang="ts">
import { ArrowLeft, Mail, Send } from "@lucide/vue";
import { ref } from "vue";
import { VForm } from "vuetify/components/VForm";
import { VTextField } from "vuetify/components/VTextField";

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
    <h1 class="text-ink text-2xl font-bold tracking-tight sm:text-3xl">Khôi phục mật khẩu</h1>
    <p class="text-ink-soft mt-2 text-sm leading-7">
      Gửi yêu cầu đến quản trị viên. Sau khi xác minh, quản trị viên sẽ gửi liên kết đặt lại mật
      khẩu qua email chính thức của trường.
    </p>

    <AppAlert v-if="sent" class="mt-6" role="status" type="success">
      Nếu email thuộc một tài khoản hợp lệ, yêu cầu đã được ghi nhận. Vui lòng chờ quản trị viên
      liên hệ qua email của trường.
    </AppAlert>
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
        class="focus-visible:outline-primary min-h-11 focus-visible:outline-2 focus-visible:outline-offset-2"
        :loading="request.pending.value"
        :prepend-icon="Send"
        size="large"
        type="submit"
        tone="primary"
      >
        Gửi yêu cầu khôi phục
      </AppButton>
    </VForm>

    <AppButton
      class="text-brand focus-visible:outline-primary mx-auto mt-5 flex min-h-11 w-fit focus-visible:outline-2"
      :prepend-icon="ArrowLeft"
      to="/login"
    >
      Về trang đăng nhập
    </AppButton>
  </div>
</template>
