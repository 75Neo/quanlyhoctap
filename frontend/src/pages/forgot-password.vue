<script setup lang="ts">
import { ArrowLeft, Mail, Send } from "@lucide/vue";
import { ref } from "vue";

definePage({ meta: { layout: "auth" } });

const email = ref("");

/**
 * No API to call: the backend auth router is still empty. When
 * `POST /api/auth/forgot-password` exists, this becomes the request and the
 * confirmation below should only show after it resolves.
 */
const backendMissing = ref(false);

const emailRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập email.",
  (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || "Email không hợp lệ.",
];

function onSubmit() {
  backendMissing.value = true;
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold tracking-tight text-ink">Khôi phục mật khẩu</h1>
    <p class="mt-1 text-sm text-ink-soft">
      Nhập email đã đăng ký, hệ thống sẽ gửi liên kết đặt lại mật khẩu.
    </p>

    <v-alert class="mt-4" density="comfortable" type="info" variant="tonal">
      Chưa có API <code>POST /api/auth/forgot-password</code> để gửi yêu cầu.
    </v-alert>

    <form class="mt-6 flex flex-col gap-4" novalidate @submit.prevent="onSubmit">
      <v-text-field
        v-model="email"
        autocomplete="username"
        label="Email"
        :prepend-inner-icon="Mail"
        :rules="emailRules"
        type="email"
      />

      <v-btn block color="primary" :prepend-icon="Send" size="large" type="submit" variant="flat">
        Gửi liên kết đặt lại
      </v-btn>
    </form>

    <p v-if="backendMissing" class="mt-4 text-center text-sm text-ink-soft" role="status">
      Yêu cầu chưa được gửi đi vì backend chưa sẵn sàng.
    </p>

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
