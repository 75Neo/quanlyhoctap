<script setup lang="ts">
import { ArrowLeft, KeyRound } from "@lucide/vue";
import { ref } from "vue";
import { useRoute } from "vue-router";
import { VForm } from "vuetify/components/VForm";

import PasswordField from "@/components/PasswordField.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { assertOk } from "@/utils/api-errors";
import { confirmPasswordRules, newPasswordRules } from "@/utils/validation";

definePage({ meta: { title: "Đặt lại mật khẩu" } });

const route = useRoute();
const session = useSessionStore();
const token = ref(new URLSearchParams(route.hash.slice(1)).get("token") ?? "");
const form = ref<VForm | null>(null);
const password = ref("");
const confirmation = ref("");
const completed = ref(false);

if (route.hash) window.history.replaceState(window.history.state, "", route.path);

const confirmRules = confirmPasswordRules(password);

const reset = useAction(async () => {
  const { response } = await api.POST("/auth/reset-password", {
    body: { token: token.value, new_password: password.value },
  });
  assertOk(response, { 400: "Liên kết không hợp lệ, đã hết hạn hoặc đã được sử dụng." });
  token.value = "";
  session.clear();
  completed.value = true;
});

async function onSubmit() {
  if (!token.value) return;
  const result = await form.value?.validate();
  if (result?.valid) await reset.run();
}
</script>

<template>
  <div>
    <h1 class="text-ink text-2xl font-bold tracking-tight sm:text-3xl">Đặt lại mật khẩu</h1>
    <p class="text-ink-soft mt-2 text-sm leading-7">
      Liên kết chỉ sử dụng được một lần và có hiệu lực trong 2 giờ.
    </p>

    <AppAlert v-if="completed" class="mt-5" type="success">
      Đã cập nhật mật khẩu. Vui lòng đăng nhập lại trên các thiết bị.
    </AppAlert>
    <AppAlert v-else-if="!token" class="mt-5" type="warning">
      Không tìm thấy liên kết khôi phục hợp lệ. Hãy yêu cầu một liên kết mới.
    </AppAlert>
    <AppAlert v-if="reset.failure.value" class="mt-5" type="error">
      {{ reset.failure.value }}
    </AppAlert>

    <VForm
      v-if="token && !completed"
      ref="form"
      class="mt-7 flex flex-col gap-2"
      @submit.prevent="onSubmit"
    >
      <PasswordField
        v-model="password"
        autocomplete="new-password"
        label="Mật khẩu mới"
        :rules="newPasswordRules"
      />
      <PasswordField
        v-model="confirmation"
        autocomplete="new-password"
        label="Nhập lại mật khẩu"
        :rules="confirmRules"
      />
      <AppButton
        block
        class="focus-visible:outline-primary mt-3 min-h-11 focus-visible:outline-2 focus-visible:outline-offset-2"
        :loading="reset.pending.value"
        :prepend-icon="KeyRound"
        size="large"
        type="submit"
        tone="primary"
      >
        Đặt lại mật khẩu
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
