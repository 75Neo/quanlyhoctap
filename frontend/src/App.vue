<script setup lang="ts">
import { computed } from "vue";
import { RouterView, useRoute } from "vue-router";
import AppLayout from "@/layouts/AppLayout.vue";
import AuthLayout from "@/layouts/AuthLayout.vue";

const route = useRoute();

/**
 * A page opts into a different shell with `definePage({ meta: { layout: "auth" } })`.
 * Anything that does not ask for a layout gets the signed-in app shell.
 */
const layout = computed(() => (route.meta.layout === "auth" ? AuthLayout : AppLayout));
</script>

<template>
  <v-app>
    <component :is="layout">
      <RouterView />
    </component>
  </v-app>
</template>
