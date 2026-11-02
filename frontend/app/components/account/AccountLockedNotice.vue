<script setup lang="ts">
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { VCard } from "vuetify/components/VCard";
import { LockKeyhole, LogOut, Mail } from "@lucide/vue";
import { useRouter } from "vue-router";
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
    class="overflow-hidden rounded-3xl border border-warning/25 bg-card"
    role="alert"
    variant="flat"
  >
    <div class="h-1.5 bg-[linear-gradient(90deg,var(--color-warning),#d9a75f)]" />
    <div class="flex flex-col gap-6 p-7 sm:flex-row sm:items-center sm:p-10">
      <span
        aria-hidden="true"
        class="grid size-16 shrink-0 place-items-center rounded-3xl bg-amber-soft text-warning"
      >
        <LockKeyhole :size="30" :stroke-width="1.6" />
      </span>
      <div class="flex-1">
        <h2 class="text-xl font-extrabold tracking-tight text-ink">Tài khoản đã bị khoá</h2>
        <p class="mt-2 max-w-2xl text-sm leading-7 text-ink-soft">
          Tài khoản đang bị tạm khoá nên bạn chưa thể sử dụng các chức năng của hệ thống. Vui lòng
          liên hệ quản trị viên để được mở khoá.
        </p>
        <p
          class="mt-3 inline-flex items-center gap-2 rounded-lg bg-canvas px-3 py-1.5 text-xs font-semibold text-ink-soft"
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
