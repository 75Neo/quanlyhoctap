<script setup lang="ts">
import { Menu, X } from "@lucide/vue";
import { useDisplay } from "vuetify";
import AppLogo from "@/components/AppLogo.vue";
import UserMenu from "@/features/shell/UserMenu.vue";
import { HOME_ROUTE } from "@/types/role";

const drawer = defineModel<boolean>("drawer", { required: true });

const { mdAndUp } = useDisplay();
</script>

<template>
  <v-app-bar class="app-topbar px-3 sm:px-5" color="surface" flat height="78">
    <v-btn
      v-if="!mdAndUp"
      aria-controls="app-navigation"
      :aria-expanded="drawer"
      :aria-label="drawer ? 'Đóng menu điều hướng' : 'Mở menu điều hướng'"
      :icon="drawer ? X : Menu"
      variant="text"
      @click="drawer = !drawer"
    />

    <RouterLink :to="HOME_ROUTE" class="inline-flex rounded-xl md:hidden">
      <AppLogo />
    </RouterLink>

    <span class="hidden items-center gap-2 text-xs font-semibold text-ink-soft md:inline-flex">
      <span class="size-2 rounded-full bg-success" />
      Không gian học tập
      <span class="mx-2 text-line">/</span>
      Cổng quản lý đào tạo
    </span>

    <v-spacer />

    <span
      class="mr-4 hidden rounded-full border border-line bg-canvas px-3 py-2 text-[11px] font-semibold text-ink-soft lg:inline-flex"
      >Cổng quản lý nội bộ</span
    >
    <UserMenu />
  </v-app-bar>
</template>
