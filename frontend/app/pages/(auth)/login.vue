<script setup lang="ts">
import { LogIn, Mail } from "@lucide/vue";
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { VForm } from "vuetify/components/VForm";
import { VTextField } from "vuetify/components/VTextField";

import { HOME_ROUTE } from "#shared/types/role";
import AppEyebrow from "@/components/AppEyebrow.vue";
import PasswordField from "@/components/PasswordField.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useSessionStore } from "@/stores/session";
import { emailRules, loginPasswordRules } from "@/utils/validation";

definePage({ meta: { title: "Đăng nhập" } });

const route = useRoute();
const router = useRouter();
const session = useSessionStore();

const form = ref<VForm | null>(null);
const email = ref("");
const password = ref("");

function redirectTarget(): string {
  const value = route.query.redirect;
  const isInternal = typeof value === "string" && value.startsWith("/") && !value.startsWith("//");
  return isInternal ? value : HOME_ROUTE;
}

const signIn = useAction(async () => {
  await session.signIn(email.value.trim(), password.value);
  await router.push(redirectTarget());
});

async function onSubmit() {
  const result = await form.value?.validate();
  if (result?.valid) await signIn.run();
}
</script>

<template>
  <div>
    <AppEyebrow>Truy cập tài khoản</AppEyebrow>
    <h1 class="text-ink mt-3 text-3xl font-extrabold tracking-[-0.05em]">Chào mừng trở lại</h1>
    <p class="text-ink-soft mt-2 text-sm leading-7">
      Đăng nhập bằng email được nhà trường cấp để tiếp tục.
    </p>

    <AppAlert v-if="route.query.changed === '1'" class="mt-5" density="comfortable" type="success">
      Đổi mật khẩu thành công. Vui lòng đăng nhập lại bằng mật khẩu mới.
    </AppAlert>
    <AppAlert v-if="signIn.failure.value" class="mt-5" density="comfortable" type="error">
      {{ signIn.failure.value }}
    </AppAlert>

    <VForm ref="form" class="mt-8 flex flex-col gap-2" @submit.prevent="onSubmit">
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
      <PasswordField
        v-model="password"
        autocomplete="current-password"
        label="Mật khẩu"
        :rules="loginPasswordRules"
      />

      <RouterLink
        class="text-brand -mt-1 self-end rounded text-sm font-semibold hover:underline"
        to="/forgot-password"
      >
        Quên mật khẩu?
      </RouterLink>

      <AppButton
        block
        class="mt-4"
        :loading="signIn.pending.value"
        :prepend-icon="LogIn"
        size="large"
        type="submit"
        tone="primary"
      >
        Đăng nhập
      </AppButton>
    </VForm>
  </div>
</template>
