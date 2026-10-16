<script setup lang="ts">
import { useDisplay } from "vuetify";
import AppLogo from "@/components/AppLogo.vue";
import UserMenu from "@/features/shell/UserMenu.vue";
import { HOME_ROUTE } from "@/types/role";

const drawer = defineModel<boolean>("drawer", { required: true });

const { mdAndUp } = useDisplay();
</script>

<template>
  <v-app-bar border color="surface" flat>
    <!--
      The drawer is permanent from `md` up, so the toggle only exists below that
      breakpoint. `$menu` / `$close` resolve through the `mdi-svg` iconset
      configured in `plugins/vuetify.ts`.
    -->
    <v-btn
      v-if="!mdAndUp"
      aria-controls="app-navigation"
      :aria-expanded="drawer"
      :aria-label="drawer ? 'Đóng menu điều hướng' : 'Mở menu điều hướng'"
      :icon="drawer ? '$close' : '$menu'"
      variant="text"
      @click="drawer = !drawer"
    />

    <RouterLink :to="HOME_ROUTE" class="inline-flex rounded-lg">
      <AppLogo />
    </RouterLink>

    <v-spacer />

    <UserMenu />
  </v-app-bar>
</template>
