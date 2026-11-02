<script setup lang="ts">
import AppButton from "@/components/ui/AppButton.vue";
import { VAppBar } from "vuetify/components/VAppBar";
import { VSpacer } from "vuetify/components/VGrid";
import { Menu, X } from "@lucide/vue";
import { computed } from "vue";
import { useRoute } from "vue-router";
import { useDisplay } from "vuetify";
import AppLogo from "@/components/AppLogo.vue";
import UserMenu from "@/components/shell/UserMenu.vue";
import { HOME_ROUTE } from "#shared/types/role";

const drawer = defineModel<boolean>("drawer", { required: true });

const route = useRoute();
const { mdAndUp } = useDisplay();
const title = computed(() => route.meta.title ?? "");
const today = new Intl.DateTimeFormat("vi-VN", {
  weekday: "long",
  day: "numeric",
  month: "long",
}).format(new Date());
</script>

<template>
  <VAppBar class="border-b border-line bg-card/85 px-2 backdrop-blur-md sm:px-5" flat height="72">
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

    <div class="hidden min-w-0 md:block">
      <p class="truncate text-sm font-extrabold text-ink">{{ title }}</p>
      <p class="text-xs text-ink-mute first-letter:uppercase">{{ today }}</p>
    </div>

    <VSpacer />

    <UserMenu />
  </VAppBar>
</template>
