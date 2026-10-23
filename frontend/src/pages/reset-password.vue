<script setup lang="ts">
import { KeyRound } from "@lucide/vue";
import { ref } from "vue";
import { useRoute } from "vue-router";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
import PasswordField from "@/components/PasswordField.vue";
import { useSessionStore } from "@/stores/session";
import { confirmPasswordRules, newPasswordRules } from "@/validation";

definePage({ meta: { layout: "auth", public: true, title: "Đặt lại mật khẩu" } });

const route = useRoute();
const session = useSessionStore();
const token = ref(new URLSearchParams(route.hash.slice(1)).get("token") ?? "");
const form = ref<VForm | null>(null);
const password = ref("");
const confirmation = ref("");
const pending = ref(false);
const failure = ref<string | null>(null);
const completed = ref(false);

// Remove the secret from the address bar before rendering, without navigation.
if (route.hash) window.history.replaceState(window.history.state, "", route.path);

const confirmRules = confirmPasswordRules(password);

async function onSubmit() {
  if (!form.value || !token.value) return;
  const { valid } = await form.value.validate();
  if (!valid) return;
  pending.value = true;
  failure.value = null;
  try {
    const { response } = await api.POST("/auth/reset-password", {
      body: { token: token.value, new_password: password.value },
    });
    assertOk(response, { 400: "Liên kết không hợp lệ, đã hết hạn hoặc đã được sử dụng." });
    token.value = "";
    session.clear();
    completed.value = true;
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <div>
    <span class="eyebrow mb-3">Bảo mật tài khoản</span>
    <h1 class="text-[29px] font-extrabold tracking-[-.06em] text-ink">Đặt lại mật khẩu</h1>
    <p class="mt-3 text-[13px] leading-7 text-ink-soft">
      Liên kết chỉ sử dụng được một lần và có hiệu lực trong 2 giờ.
    </p>

    <v-alert v-if="completed" class="mt-4" type="success" variant="tonal">
      Đã cập nhật mật khẩu. Vui lòng đăng nhập lại trên các thiết bị.
    </v-alert>
    <v-alert v-else-if="!token" class="mt-4" type="warning" variant="tonal">
      Không tìm thấy liên kết khôi phục hợp lệ. Hãy yêu cầu một liên kết mới.
    </v-alert>
    <v-alert v-if="failure" class="mt-4" type="error" variant="tonal">{{ failure }}</v-alert>

    <v-form
      v-if="token && !completed"
      ref="form"
      class="mt-6 flex flex-col gap-4"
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
      <v-btn block color="primary" :loading="pending" :prepend-icon="KeyRound" type="submit"
        >Đặt lại mật khẩu</v-btn
      >
    </v-form>

    <div class="mt-6 text-center">
      <RouterLink class="text-sm font-semibold text-brand hover:underline" to="/login"
        >Về trang đăng nhập</RouterLink
      >
    </div>
  </div>
</template>
