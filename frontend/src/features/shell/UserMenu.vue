<script setup lang="ts">
import { KeyRound, LogOut } from "@lucide/vue";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";
import { describeFailure } from "@/api/errors";
import { useSessionStore } from "@/stores/session";
import { ROLE_LABELS } from "@/types/role";

const router = useRouter();
const session = useSessionStore();

const pending = ref(false);
const failure = ref<string | null>(null);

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
  failure.value = null;
  try {
    await session.signOut();
    await router.push("/login");
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    pending.value = false;
  }
}
</script>

<template>
  <v-menu location="bottom end">
    <template #activator="{ props: activatorProps }">
      <v-btn
        v-bind="activatorProps"
        :aria-label="`Tài khoản của ${displayName}`"
        class="!h-11 !rounded-full !bg-[#f1f5ef] px-2"
        variant="text"
      >
        <v-avatar aria-hidden="true" color="primary" size="33">
          <span class="text-xs font-semibold">{{ initials }}</span>
        </v-avatar>
        <span class="ml-2 hidden max-w-40 truncate text-xs font-bold sm:inline">{{
          displayName
        }}</span>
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
      <v-list-item :disabled="pending" :prepend-icon="LogOut" title="Đăng xuất" @click="signOut" />
    </v-list>
  </v-menu>
  <v-snackbar :model-value="Boolean(failure)" color="error" @update:model-value="failure = null">
    {{ failure }}
  </v-snackbar>
</template>
