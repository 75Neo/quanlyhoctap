<script setup lang="ts">
import { LockKeyhole, LogOut, Mail } from "@lucide/vue";
import { useRouter } from "vue-router";
import { VCard } from "vuetify/components/VCard";

import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useSessionStore } from "@/stores/session";

const router = useRouter();
const session = useSessionStore();

const signOut = useAction(async () => {
  await session.signOut();
  await router.push("/login");
});
</script>

<template>
  <VCard
    class="border-warning/25 bg-card overflow-hidden rounded-3xl border"
    role="alert"
    variant="flat"
  >
    <div class="h-1.5 bg-[linear-gradient(90deg,var(--color-warning),#d9a75f)]" />
    <div class="flex flex-col gap-6 p-7 sm:flex-row sm:items-center sm:p-10">
      <span
        aria-hidden="true"
        class="bg-amber-soft text-warning grid size-16 shrink-0 place-items-center rounded-3xl"
      >
        <LockKeyhole :size="30" :stroke-width="1.6" />
      </span>
      <div class="flex-1">
        <h2 class="text-ink text-xl font-extrabold tracking-tight">Tài khoản đã bị khoá</h2>
        <p class="text-ink-soft mt-2 max-w-2xl text-sm leading-7">
          Tài khoản đang bị tạm khoá nên bạn chưa thể sử dụng các chức năng của hệ thống. Vui lòng
          liên hệ quản trị viên để được mở khoá.
        </p>
        <p
          class="bg-canvas text-ink-soft mt-3 inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-semibold"
        >
          <Mail aria-hidden="true" :size="14" /> {{ session.user?.email }}
        </p>
      </div>
      <AppButton
        :loading="signOut.pending.value"
        :prepend-icon="LogOut"
        size="large"
        @click="signOut.run()"
        tone="tonal"
      >
        Đăng xuất
      </AppButton>
    </div>
    <AppAlert v-if="signOut.failure.value" class="mx-7 mb-7" density="compact" type="error">
      {{ signOut.failure.value }}
    </AppAlert>
  </VCard>
</template>
