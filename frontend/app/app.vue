<script setup lang="ts">
import { VApp } from "vuetify/components/VApp";

import AuthLayout from "@/components/shell/AuthLayout.vue";
</script>

<template>
  <VApp class="bg-canvas text-ink font-sans">
    <RouterView v-slot="{ Component, route }">
      <AuthLayout v-if="route.meta.public">
        <component :is="Component" :key="route.path" />
      </AuthLayout>
      <component :is="Component" v-else />
    </RouterView>
  </VApp>
</template>
