<script setup lang="ts">
import AppLogo from "@/components/AppLogo.vue";
</script>

<template>
  <main class="flex min-h-screen flex-1 flex-col items-center justify-center px-4 py-10 sm:px-6">
    <AppLogo class="mb-6" />

    <v-card class="w-full max-w-md p-6 sm:p-8" elevation="2">
      <slot />
    </v-card>

    <p class="mt-6 text-center text-xs text-ink-soft">
      Hệ thống quản lý đào tạo &amp; học tập
    </p>
  </main>
</template>
