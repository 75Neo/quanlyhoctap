<script setup lang="ts">
import AppButton from "@/components/ui/AppButton.vue";
import { VAppBar } from "vuetify/components/VAppBar";
import { VChip } from "vuetify/components/VChip";
import { CalendarDays, Menu, X } from "@lucide/vue";
import { useDisplay } from "vuetify";
import AppLogo from "@/components/AppLogo.vue";
import AppBreadcrumbs from "@/components/shell/AppBreadcrumbs.vue";
import NotificationBell from "@/components/shell/NotificationBell.vue";
import QuickNav from "@/components/shell/QuickNav.vue";
import UserMenu from "@/components/shell/UserMenu.vue";
import { useSessionStore } from "@/stores/session";
import { HOME_ROUTE } from "#shared/types/role";

const drawer = defineModel<boolean>("drawer", { required: true });
const session = useSessionStore();

const { mdAndUp } = useDisplay();
const today = new Intl.DateTimeFormat("vi-VN", {
  weekday: "long",
  day: "numeric",
  month: "numeric",
  year: "numeric",
}).format(new Date());
</script>

<template>
  <VAppBar class="border-b border-line bg-card/85 backdrop-blur-md" flat height="72">
    <div class="flex w-full items-center gap-3 px-2 sm:px-5 lg:gap-6">
      <AppButton
        v-if="!mdAndUp"
        aria-controls="app-navigation"
        :aria-expanded="drawer"
        :aria-label="drawer ? 'Đóng menu điều hướng' : 'Mở menu điều hướng'"
        :icon="drawer ? X : Menu"
        @click="drawer = !drawer"
        tone="text"
      />

      <RouterLink :to="HOME_ROUTE" class="inline-flex rounded-xl md:hidden">
        <AppLogo />
      </RouterLink>

      <nav aria-label="Vị trí hiện tại" class="hidden min-w-0 flex-1 md:block">
        <AppBreadcrumbs inline />
      </nav>

      <div class="ml-auto flex shrink-0 items-center gap-2">
        <QuickNav v-if="mdAndUp && !session.isLocked" class="w-64 lg:w-80" />
        <VChip
          class="hidden border-line text-xs font-semibold text-ink-soft lg:inline-flex"
          :prepend-icon="CalendarDays"
          variant="outlined"
        >
          <span class="first-letter:uppercase">{{ today }}</span>
        </VChip>
        <NotificationBell v-if="!session.isLocked" />
        <UserMenu />
      </div>
    </div>
  </VAppBar>
</template>
