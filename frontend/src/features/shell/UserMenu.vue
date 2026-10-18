<script setup lang="ts">
import { KeyRound, LogOut } from "@lucide/vue";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";
import { useSessionStore } from "@/stores/session";
import { ROLE_LABELS } from "@/types/role";

const router = useRouter();
const session = useSessionStore();

const pending = ref(false);

const displayName = computed(() => session.user?.full_name ?? "");
const email = computed(() => session.user?.email ?? "");
const roleLabel = computed(() => (session.role ? ROLE_LABELS[session.role] : ""));

const initials = computed(() =>
  displayName.value
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((word) => word[0]?.toUpperCase() ?? "")
    .join(""),
);

async function signOut() {
  pending.value = true;
  await session.signOut();
  await router.push("/login");
}
</script>

<template>
  <v-menu location="bottom end">
    <template #activator="{ props: activatorProps }">
      <v-btn
        v-bind="activatorProps"
        :aria-label="`Tài khoản của ${displayName}`"
        variant="text"
      >
        <v-avatar aria-hidden="true" color="primary" size="32">
          <span class="text-xs font-semibold">{{ initials }}</span>
        </v-avatar>
        <span class="ml-2 hidden text-sm font-semibold sm:inline">{{ displayName }}</span>
      </v-btn>
    </template>

    <v-list density="comfortable" min-width="280">
      <v-list-item :subtitle="email" :title="displayName">
        <template #append>
          <v-chip size="small" variant="tonal">{{ roleLabel }}</v-chip>
        </template>
      </v-list-item>

      <v-divider class="my-2" />

      <v-list-item :prepend-icon="KeyRound" title="Đổi mật khẩu" to="/change-password" />
      <v-list-item
        :disabled="pending"
        :prepend-icon="LogOut"
        title="Đăng xuất"
        @click="signOut"
      />
    </v-list>
  </v-menu>
</template>
