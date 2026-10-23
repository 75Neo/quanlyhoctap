<script setup lang="ts">
import { useDisplay } from "vuetify";
import { ref, watch } from "vue";
import AppBar from "@/features/shell/AppBar.vue";
import AppBreadcrumbs from "@/features/shell/AppBreadcrumbs.vue";
import NavigationDrawer from "@/features/shell/NavigationDrawer.vue";

const { mdAndUp } = useDisplay();

const drawer = ref(mdAndUp.value);
watch(mdAndUp, (isDesktop) => {
  drawer.value = isDesktop;
});
</script>

<template>
  <a class="skip-link" href="#main-content">Bỏ qua tới nội dung chính</a>

  <NavigationDrawer v-model="drawer" />
  <AppBar v-model:drawer="drawer" />

  <v-main id="main-content" class="app-frame" tabindex="-1">
    <div class="app-content">
      <AppBreadcrumbs />
      <slot />
    </div>
  </v-main>
</template>
