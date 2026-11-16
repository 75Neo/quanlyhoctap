<script setup lang="ts">
import { ChevronDown, KeyRound, LogOut } from "@lucide/vue";
import { computed } from "vue";
import { useRouter } from "vue-router";
import { VAvatar } from "vuetify/components/VAvatar";
import { VCard } from "vuetify/components/VCard";
import { VDivider } from "vuetify/components/VDivider";
import { VList, VListItem } from "vuetify/components/VList";
import { VMenu } from "vuetify/components/VMenu";
import { VSnackbar } from "vuetify/components/VSnackbar";

import { ROLE_LABELS } from "#shared/types/role";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useSessionStore } from "@/stores/session";

const router = useRouter();
const session = useSessionStore();

const displayName = computed(() => session.user?.full_name ?? "");
const roleLabel = computed(() => (session.role ? ROLE_LABELS[session.role] : ""));
const initials = computed(() =>
  displayName.value
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((word) => word[0]?.toUpperCase() ?? "")
    .join(""),
);

const signOut = useAction(async () => {
  await session.signOut();
  await router.push("/login");
});
</script>

<template>
  <VMenu location="bottom end" offset="8">
    <template #activator="{ props: activatorProps }">
      <AppButton
        v-bind="activatorProps"
        :aria-label="`Tài khoản của ${displayName}`"
        class="bg-brand-50 h-11 rounded-full pr-3 pl-1.5"
        tone="text"
      >
        <VAvatar aria-hidden="true" class="bg-brand text-on-primary" size="32">
          <span class="text-xs font-bold">{{ initials }}</span>
        </VAvatar>
        <span class="ml-2 hidden max-w-40 truncate text-left sm:block">
          <span class="text-ink block text-xs font-extrabold">{{ displayName }}</span>
          <span class="text-ink-mute block text-[10px] font-semibold">{{ roleLabel }}</span>
        </span>
        <ChevronDown aria-hidden="true" class="text-ink-mute ml-1" :size="16" />
      </AppButton>
    </template>

    <VCard class="border-line min-w-72 rounded-2xl border p-2" variant="flat">
      <div class="flex items-center gap-3 px-3 py-3">
        <VAvatar aria-hidden="true" class="bg-brand-100 text-brand-800" size="40">
          <span class="text-sm font-extrabold">{{ initials }}</span>
        </VAvatar>
        <div class="min-w-0">
          <p class="text-ink truncate text-sm font-extrabold">{{ displayName }}</p>
          <p class="text-ink-mute truncate text-xs">{{ session.user?.email }}</p>
        </div>
      </div>
      <VDivider class="my-1" />
      <VList class="p-0" density="comfortable">
        <VListItem
          v-if="!session.isLocked"
          class="rounded-lg text-sm"
          :prepend-icon="KeyRound"
          title="Đổi mật khẩu"
          to="/change-password"
        />
        <VListItem
          class="text-error rounded-lg text-sm"
          :disabled="signOut.pending.value"
          :prepend-icon="LogOut"
          title="Đăng xuất"
          @click="signOut.run()"
        />
      </VList>
    </VCard>
  </VMenu>
  <VSnackbar
    class="[&_.v-snackbar\_\_wrapper]:rounded-control"
    location="bottom end"
    :model-value="Boolean(signOut.failure.value)"
  >
    {{ signOut.failure.value }}
  </VSnackbar>
</template>
