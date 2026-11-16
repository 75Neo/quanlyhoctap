<script setup lang="ts">
import { ChevronDown } from "@lucide/vue";
import { computed, ref, watch } from "vue";
import {
  VCard,
  VCardActions,
  VCardSubtitle,
  VCardText,
  VCardTitle,
} from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VForm } from "vuetify/components/VForm";
import { VSpacer } from "vuetify/components/VGrid";
import { VSelect } from "vuetify/components/VSelect";
import { VTextField } from "vuetify/components/VTextField";

import type { components } from "#shared/types/api";
import { ROLES, ROLE_LABELS, type Role } from "#shared/types/role";
import { USER_STATUSES, USER_STATUS_LABELS, type User, type UserStatus } from "#shared/types/user";
import PasswordField from "@/components/PasswordField.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { assertOk } from "@/utils/api-errors";
import { accountPasswordRules, emailRules, fullNameRules } from "@/utils/validation";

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

const save = useAction(async () => {
  if (props.account) {
    const body = changes();
    if (Object.keys(body).length > 0) {
      const { response } = await api.PATCH("/auth/users/{user_id}", {
        params: { path: { user_id: props.account.id } },
        body,
      });
      assertOk(response, MESSAGES);
      emit("saved", "Đã lưu thay đổi.");
    }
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
});

watch(open, (value) => {
  if (!value) return;
  save.error.value = undefined;
  password.value = "";
  email.value = props.account?.email ?? "";
  fullName.value = props.account?.full_name ?? "";
  role.value = props.account?.role ?? "STUDENT";
  status.value = props.account?.status ?? "ACTIVE";
  form.value?.resetValidation();
});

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
  const result = await form.value?.validate();
  if (result?.valid) await save.run();
}
</script>

<template>
  <VDialog v-model="open" :aria-labelledby="titleId" max-width="560">
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VForm ref="form" @submit.prevent="onSubmit">
        <VCardTitle :id="titleId" class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          {{ isEdit ? "Sửa tài khoản" : "Thêm tài khoản" }}
        </VCardTitle>
        <VCardSubtitle class="text-ink-soft text-sm">
          {{
            isEdit
              ? "Cập nhật thông tin và quyền truy cập."
              : "Tài khoản mới có thể đăng nhập ngay."
          }}
        </VCardSubtitle>

        <VCardText class="flex flex-col gap-1 pt-5">
          <AppAlert v-if="save.failure.value" class="mb-3" density="comfortable" type="error">
            {{ save.failure.value }}
          </AppAlert>

          <VTextField
            v-model="fullName"
            label="Họ và tên"
            :rules="fullNameRules"
            color="primary"
            density="comfortable"
            rounded="lg"
            variant="outlined"
          />
          <VTextField
            v-model="email"
            autocomplete="off"
            label="Email"
            :rules="emailRules"
            type="email"
            color="primary"
            density="comfortable"
            rounded="lg"
            variant="outlined"
          />
          <div class="grid gap-x-4 sm:grid-cols-2">
            <VSelect
              v-model="role"
              :disabled="isSelf"
              :items="roleOptions"
              label="Vai trò"
              color="primary"
              density="comfortable"
              rounded="lg"
              variant="outlined"
              :menu-icon="ChevronDown"
            />
            <VSelect
              v-if="isEdit"
              v-model="status"
              :disabled="isSelf"
              :items="statusOptions"
              label="Trạng thái"
              color="primary"
              density="comfortable"
              rounded="lg"
              variant="outlined"
              :menu-icon="ChevronDown"
            />
          </div>
          <p v-if="isSelf" class="text-ink-mute text-xs">
            Không thể đổi vai trò hoặc trạng thái của chính mình.
          </p>
          <PasswordField
            v-if="!isEdit"
            v-model="password"
            autocomplete="new-password"
            label="Mật khẩu"
            :rules="accountPasswordRules"
          />
        </VCardText>

        <VCardActions class="gap-2 px-6 pb-5">
          <VSpacer />
          <AppButton :disabled="save.pending.value" @click="open = false" tone="text"
            >Huỷ</AppButton
          >
          <AppButton :loading="save.pending.value" type="submit" tone="primary">
            {{ isEdit ? "Lưu thay đổi" : "Tạo tài khoản" }}
          </AppButton>
        </VCardActions>
      </VForm>
    </VCard>
  </VDialog>
</template>
