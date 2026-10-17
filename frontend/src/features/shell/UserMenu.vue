<script setup lang="ts">
import { KeyRound, LogOut, UserRound } from "@lucide/vue";
import { computed } from "vue";
import { ROLES, ROLE_LABELS, type Role } from "@/types/role";
import { useSessionStore } from "@/stores/session";

const session = useSessionStore();

const roleOptions = ROLES.map((role) => ({ title: ROLE_LABELS[role], value: role }));

const role = computed({
  get: () => session.role,
  set: (value: Role) => session.setRole(value),
});
</script>

<template>
  <v-menu :close-on-content-click="false" location="bottom end">
    <template #activator="{ props: activatorProps }">
      <v-btn
        v-bind="activatorProps"
        :aria-label="`Tài khoản — ${ROLE_LABELS[session.role]}`"
        variant="text"
      >
        <v-avatar color="primary" size="32">
          <UserRound aria-hidden="true" class="size-4" />
        </v-avatar>
        <span class="ml-2 hidden text-sm font-semibold sm:inline">{{ ROLE_LABELS[session.role] }}</span>
      </v-btn>
    </template>

    <v-list density="comfortable" min-width="280">
      <v-list-item :subtitle="ROLE_LABELS[session.role]" title="Chưa đăng nhập" />

      <v-divider class="my-2" />

      <v-list-item :prepend-icon="KeyRound" title="Đổi mật khẩu" to="/change-password" />
      <v-list-item
        :prepend-icon="LogOut"
        disabled
        subtitle="Chưa nối API"
        title="Đăng xuất"
      />

      <v-divider class="my-2" />

      <div class="px-4 pb-2">
        <v-select
          v-model="role"
          density="compact"
          hide-details
          :items="roleOptions"
          label="Vai trò"
        />
        <p class="mt-2 text-xs text-ink-soft">
          Chưa có đăng nhập nên vai trò chỉ là lựa chọn tạm để xem menu của từng vai trò.
        </p>
      </div>
    </v-list>
  </v-menu>
</template>
