<script setup lang="ts">
import { useDisplay } from "vuetify";
import { ref, watch } from "vue";
import AppBar from "@/features/shell/AppBar.vue";
import AppBreadcrumbs from "@/features/shell/AppBreadcrumbs.vue";
import NavigationDrawer from "@/features/shell/NavigationDrawer.vue";

const { mdAndUp } = useDisplay();

/** Open on desktop, closed on mobile; kept in sync when the breakpoint changes. */
const drawer = ref(mdAndUp.value);
watch(mdAndUp, (isDesktop) => {
  drawer.value = isDesktop;
});
</script>

<template>
  <a class="skip-link" href="#main-content">Bỏ qua tới nội dung chính</a>

  <NavigationDrawer v-model="drawer" />
  <AppBar v-model:drawer="drawer" />

  <!-- `v-main` renders the single <main> of the page; the skip link focuses it. -->
  <v-main id="main-content" tabindex="-1">
    <v-container class="py-6">
      <AppBreadcrumbs />
      <slot />
    </v-container>
  </v-main>
</template>
