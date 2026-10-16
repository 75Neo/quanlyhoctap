<script setup lang="ts">
import { LogIn, Mail } from "@lucide/vue";
import { ref } from "vue";
import PasswordField from "@/components/PasswordField.vue";

definePage({ meta: { layout: "auth" } });

const email = ref("");
const password = ref("");

/**
 * The backend auth router is still empty, so there is nothing to post to. Once
 * `POST /api/auth/login` exists, this handler becomes the request and pushes
 * `HOME_ROUTE` on success; the validation above it stays as is.
 */
const backendMissing = ref(false);

const emailRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập email.",
  (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || "Email không hợp lệ.",
];

const passwordRules = [(value: string) => Boolean(value) || "Vui lòng nhập mật khẩu."];

function onSubmit() {
  backendMissing.value = true;
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold tracking-tight text-ink">Đăng nhập</h1>
    <p class="mt-1 text-sm text-ink-soft">
      Dùng email nội bộ do nhà trường cấp để vào hệ thống.
    </p>

    <v-alert
      class="mt-4"
      density="comfortable"
      :type="backendMissing ? 'warning' : 'info'"
      variant="tonal"
    >
      <template v-if="backendMissing">
        Chưa có API <code>POST /api/auth/login</code> để gọi, nên chưa thể đăng nhập.
      </template>
      <template v-else>
        Cổng đăng nhập chưa nối backend. Biểu mẫu hiện chỉ kiểm tra dữ liệu nhập.
      </template>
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

      <PasswordField
        v-model="password"
        autocomplete="current-password"
        label="Mật khẩu"
        :rules="passwordRules"
      />

      <div class="flex justify-end">
        <RouterLink
          class="rounded text-sm font-semibold text-brand hover:underline"
          to="/forgot-password"
        >
          Quên mật khẩu?
        </RouterLink>
      </div>

      <v-btn block color="primary" :prepend-icon="LogIn" size="large" type="submit" variant="flat">
        Đăng nhập
      </v-btn>
    </form>
  </div>
</template>
