<script setup lang="ts">
import { ArrowLeft, Mail, Send } from "@lucide/vue";
import { ref } from "vue";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";

definePage({ meta: { layout: "auth", public: true, title: "Khôi phục mật khẩu" } });

const email = ref("");
const form = ref<VForm | null>(null);
const pending = ref(false);
const sent = ref(false);
const failure = ref<string | null>(null);

const emailRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập email.",
  (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || "Email không hợp lệ.",
];

async function onSubmit() {
  if (!form.value) return;
  const { valid } = await form.value.validate();
  if (!valid) return;
  pending.value = true;
  failure.value = null;
  try {
    const { response } = await api.POST("/auth/forgot-password", {
      body: { email: email.value.trim() },
    });
    assertOk(response);
    sent.value = true;
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold tracking-tight text-ink">Khôi phục mật khẩu</h1>
    <p class="mt-1 text-sm text-ink-soft">
      Gửi yêu cầu đến quản trị viên. Sau khi xác minh, quản trị viên sẽ gửi liên kết đặt lại mật khẩu
      qua email chính thức của trường.
    </p>

    <v-alert v-if="sent" class="mt-4" type="success" variant="tonal" role="status">
      Nếu email thuộc một tài khoản hợp lệ, yêu cầu đã được ghi nhận. Vui lòng chờ quản trị viên
      liên hệ qua email của trường.
    </v-alert>
    <v-alert v-if="failure" class="mt-4" type="error" variant="tonal">{{ failure }}</v-alert>

    <v-form v-if="!sent" ref="form" class="mt-6 flex flex-col gap-4" @submit.prevent="onSubmit">
      <v-text-field
        v-model="email"
        autocomplete="username"
        label="Email"
        :prepend-inner-icon="Mail"
        :rules="emailRules"
        type="email"
      />

      <v-btn block color="primary" :loading="pending" :prepend-icon="Send" size="large" type="submit" variant="flat">
        Gửi yêu cầu khôi phục
      </v-btn>
    </v-form>

    <div class="mt-6 text-center">
      <RouterLink
        class="inline-flex items-center gap-1 rounded text-sm font-semibold text-brand hover:underline"
        to="/login"
      >
        <ArrowLeft aria-hidden="true" class="size-4" />
        Về trang đăng nhập
      </RouterLink>
    </div>
  </div>
</template>
