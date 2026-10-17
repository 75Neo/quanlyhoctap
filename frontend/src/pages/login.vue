<script setup lang="ts">
import { LogIn, Mail } from "@lucide/vue";
import { ref } from "vue";
import PasswordField from "@/components/PasswordField.vue";

definePage({ meta: { layout: "auth", title: "Đăng nhập" } });

const email = ref("");
const password = ref("");
const notWired = ref(false);

const emailRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập email.",
  (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) || "Email không hợp lệ.",
];

const passwordRules = [(value: string) => Boolean(value) || "Vui lòng nhập mật khẩu."];

function onSubmit() {
  notWired.value = true;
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
      :type="notWired ? 'warning' : 'info'"
      variant="tonal"
    >
      <template v-if="notWired">
        Biểu mẫu chưa nối API nên chưa có yêu cầu nào được gửi tới
        <code>POST /auth/login</code>.
      </template>
      <template v-else>
        Biểu mẫu chưa nối API đăng nhập, hiện chỉ kiểm tra dữ liệu nhập.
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
