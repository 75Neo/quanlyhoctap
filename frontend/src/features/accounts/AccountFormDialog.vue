<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { VForm } from "vuetify/components";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
import type { components } from "@/api/schema";
import PasswordField from "@/components/PasswordField.vue";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { useSessionStore } from "@/stores/session";
import { ROLES, ROLE_LABELS, type Role } from "@/types/role";
import { USER_STATUSES, USER_STATUS_LABELS, type User, type UserStatus } from "@/types/user";

const MESSAGES = {
  404: "Không tìm thấy tài khoản.",
  409: "Email này đã được dùng cho tài khoản khác.",
};

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ account: User | null }>();
const emit = defineEmits<{ saved: [message: string] }>();

const session = useSessionStore();

useReturnFocus(open);

const isEdit = computed(() => props.account !== null);
/** The API rejects `role` changes on your own account (403) and never accepts ADMIN. */
const isSelf = computed(() => props.account?.id === session.user?.id);

const roleOptions = ROLES.map((role) => ({
  title: ROLE_LABELS[role],
  value: role,
  props: { disabled: role === "ADMIN" },
}));

const statusOptions = USER_STATUSES.map((status) => ({
  title: USER_STATUS_LABELS[status],
  value: status,
}));

const titleId = "account-form-title";
const form = ref<VForm | null>(null);
const email = ref("");
const fullName = ref("");
const role = ref<Role>("STUDENT");
const status = ref<UserStatus>("ACTIVE");
const password = ref("");
const pending = ref(false);
const failure = ref<string | null>(null);

const emailRules = [
  (value: string) => Boolean(value.trim()) || "Vui lòng nhập email.",
  (value: string) =>
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim()) || "Email không hợp lệ.",
];

const nameRules = [(value: string) => Boolean(value.trim()) || "Vui lòng nhập họ và tên."];

const passwordRules = [
  (value: string) => Boolean(value) || "Vui lòng nhập mật khẩu.",
  (value: string) => value.length >= 12 || "Mật khẩu phải có ít nhất 12 ký tự.",
];

watch(open, (value) => {
  if (!value) return;
  failure.value = null;
  password.value = "";
  email.value = props.account?.email ?? "";
  fullName.value = props.account?.full_name ?? "";
  role.value = props.account?.role ?? "STUDENT";
  status.value = props.account?.status ?? "ACTIVE";
  form.value?.resetValidation();
});

/** Only changed fields are sent: the API rejects an empty body and refuses `role: ADMIN`. */
function changes(): components["schemas"]["UpdateUserBody"] {
  const account = props.account;
  if (!account) return {};

  const body: components["schemas"]["UpdateUserBody"] = {};
  if (fullName.value.trim() !== account.full_name) body.full_name = fullName.value.trim();
  if (email.value.trim() !== account.email) body.email = email.value.trim();
  if (!isSelf.value && role.value !== account.role) body.role = role.value;
  if (!isSelf.value && status.value !== account.status) body.status = status.value;
  return body;
}

async function onSubmit() {
  if (!form.value) return;

  const { valid } = await form.value.validate();
  if (!valid) return;

  pending.value = true;
  failure.value = null;
  try {
    if (props.account) {
      const body = changes();
      if (Object.keys(body).length === 0) {
        open.value = false;
        return;
      }
      const { response } = await api.PATCH("/auth/users/{user_id}", {
        params: { path: { user_id: props.account.id } },
        body,
      });
      assertOk(response, MESSAGES);
      emit("saved", "Đã lưu thay đổi.");
    } else {
      const { response } = await api.POST("/auth/users", {
        body: {
          email: email.value.trim(),
          password: password.value,
          full_name: fullName.value.trim(),
          role: role.value,
        },
      });
      assertOk(response, MESSAGES);
      emit("saved", "Đã tạo tài khoản.");
    }
    open.value = false;
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <v-dialog v-model="open" :aria-labelledby="titleId" max-width="560">
    <v-card>
      <v-form ref="form" @submit.prevent="onSubmit">
        <v-card-title :id="titleId" class="text-base font-bold">
          {{ isEdit ? "Sửa tài khoản" : "Thêm tài khoản" }}
        </v-card-title>

        <v-card-text class="flex flex-col gap-1">
          <v-alert
            v-if="failure"
            class="mb-3"
            density="comfortable"
            type="error"
            variant="tonal"
          >
            {{ failure }}
          </v-alert>

          <v-text-field v-model="fullName" label="Họ và tên" :rules="nameRules" />
          <v-text-field
            v-model="email"
            autocomplete="off"
            label="Email"
            :rules="emailRules"
            type="email"
          />

          <v-select v-model="role" :disabled="isSelf" :items="roleOptions" label="Vai trò" />

          <v-select
            v-if="isEdit"
            v-model="status"
            :disabled="isSelf"
            :items="statusOptions"
            label="Trạng thái"
          />

          <p v-if="isSelf" class="text-xs text-ink-soft">
            Không thể đổi vai trò hoặc trạng thái của chính mình.
          </p>

          <PasswordField
            v-if="!isEdit"
            v-model="password"
            autocomplete="new-password"
            label="Mật khẩu"
            :rules="passwordRules"
          />
        </v-card-text>

        <v-card-actions class="px-6 pb-4">
          <v-spacer />
          <v-btn :disabled="pending" variant="text" @click="open = false">Huỷ</v-btn>
          <v-btn color="primary" :loading="pending" type="submit" variant="flat">
            {{ isEdit ? "Lưu thay đổi" : "Tạo tài khoản" }}
          </v-btn>
        </v-card-actions>
      </v-form>
    </v-card>
  </v-dialog>
</template>
