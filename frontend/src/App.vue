<script setup lang="ts">
import { computed } from "vue";
import { RouterView, useRoute } from "vue-router";
import AppLayout from "@/layouts/AppLayout.vue";
import AuthLayout from "@/layouts/AuthLayout.vue";

const route = useRoute();

// A page opts into `AuthLayout` with `definePage({ meta: { layout: "auth" } })`.
const layout = computed(() => (route.meta.layout === "auth" ? AuthLayout : AppLayout));
</script>

<template>
  <v-app>
    <component :is="layout">
      <RouterView v-slot="{ Component }">
        <Transition name="view" mode="out-in">
          <component :is="Component" :key="route.path" />
        </Transition>
      </RouterView>
    </component>
  </v-app>
</template>
