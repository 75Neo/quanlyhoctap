<script setup lang="ts">
import { LogIn, Mail } from "@lucide/vue";
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import type { VForm } from "vuetify/components";
import { describeFailure } from "@/api/errors";
import PasswordField from "@/components/PasswordField.vue";
import { useSessionStore } from "@/stores/session";
import { HOME_ROUTE } from "@/types/role";

definePage({ meta: { layout: "auth", public: true, title: "Đăng nhập" } });

const route = useRoute();
const router = useRouter();
const session = useSessionStore();

const form = ref<VForm | null>(null);
const email = ref("");
const password = ref("");
const pending = ref(false);
const failure = ref<string | null>(null);

const emailRules = [
  (value: string) => Boolean(value.trim()) || "Vui lòng nhập email.",
  (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim()) || "Email không hợp lệ.",
];

const passwordRules = [(value: string) => Boolean(value) || "Vui lòng nhập mật khẩu."];

/** Only an in-app path is accepted, so `?redirect=` cannot send the browser elsewhere. */
function redirectTarget(): string {
  const value = route.query.redirect;
  const isInternal = typeof value === "string" && value.startsWith("/") && !value.startsWith("//");
  return isInternal ? value : HOME_ROUTE;
}

async function onSubmit() {
  if (!form.value) return;

  const { valid } = await form.value.validate();
  if (!valid) return;

  pending.value = true;
  failure.value = null;
  try {
    await session.signIn(email.value.trim(), password.value);
    await router.push(redirectTarget());
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold tracking-tight text-ink">Đăng nhập</h1>
    <p class="mt-1 text-sm text-ink-soft">
      Dùng email nội bộ do nhà trường cấp để vào hệ thống.
    </p>

    <v-alert
      v-if="route.query.changed === '1'"
      class="mt-4"
      density="comfortable"
      type="success"
      variant="tonal"
    >
      Đổi mật khẩu thành công. Vui lòng đăng nhập lại bằng mật khẩu mới.
    </v-alert>

    <v-alert
      v-if="failure"
      class="mt-4"
      density="comfortable"
      type="error"
      variant="tonal"
    >
      {{ failure }}
    </v-alert>

    <v-form ref="form" class="mt-6 flex flex-col gap-4" @submit.prevent="onSubmit">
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

      <v-btn
        block
        color="primary"
        :loading="pending"
        :prepend-icon="LogIn"
        size="large"
        type="submit"
        variant="flat"
      >
        Đăng nhập
      </v-btn>
    </v-form>
  </div>
</template>
