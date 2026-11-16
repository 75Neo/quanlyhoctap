<script setup lang="ts">
import { syncRef } from "@vueuse/core";
import { ref } from "vue";
import { useDisplay } from "vuetify";
import { VMain } from "vuetify/components/VMain";
import { VSnackbar } from "vuetify/components/VSnackbar";

import AppBar from "@/components/shell/AppBar.vue";
import AppBreadcrumbs from "@/components/shell/AppBreadcrumbs.vue";
import NavigationDrawer from "@/components/shell/NavigationDrawer.vue";
import { useNoticeStore } from "@/stores/notice";

const { mdAndUp } = useDisplay();
const drawer = ref(mdAndUp.value);
syncRef(mdAndUp, drawer, { direction: "ltr" });

const notice = useNoticeStore();
</script>

<template>
  <a
    class="focus:bg-card focus:text-ink sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-[3000] focus:rounded-lg focus:px-3 focus:py-2 focus:text-sm focus:font-semibold focus:shadow-lg"
    href="#main-content"
  >
    Bỏ qua tới nội dung chính
  </a>

  <NavigationDrawer v-model="drawer" />
  <AppBar v-model:drawer="drawer" />

  <VMain
    id="main-content"
    class="bg-canvas min-h-dvh bg-[radial-gradient(circle_at_100%_0%,var(--color-brand-50),transparent_36rem)] focus:outline-none"
    tabindex="-1"
  >
    <div class="mx-auto w-full max-w-7xl px-4 pt-6 pb-20 sm:px-8 md:pt-8 lg:px-10">
      <AppBreadcrumbs class="md:hidden" />
      <RouterView v-slot="{ Component, route }">
        <Transition
          mode="out-in"
          enter-active-class="transition duration-300 ease-out motion-reduce:transition-none"
          enter-from-class="translate-y-2 opacity-0"
        >
          <component :is="Component" :key="route.path" />
        </Transition>
      </RouterView>
    </div>
  </VMain>

  <VSnackbar
    class="[&_.v-snackbar\_\_wrapper]:rounded-control"
    location="bottom end"
    :model-value="Boolean(notice.message)"
    :timeout="4000"
    @update:model-value="notice.dismiss()"
  >
    {{ notice.message }}
  </VSnackbar>
</template>
