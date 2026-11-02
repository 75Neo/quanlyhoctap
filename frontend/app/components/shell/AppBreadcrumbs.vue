<script setup lang="ts">
import { VBreadcrumbs } from "vuetify/components/VBreadcrumbs";
import { computed } from "vue";
import { useRoute } from "vue-router";
import { useSessionStore } from "@/stores/session";
import { navigationFor } from "@/utils/navigation";

const route = useRoute();
const session = useSessionStore();

const items = computed(() => {
  if (!session.role) return [];
  for (const group of navigationFor(session.role, session.isLocked)) {
    const item = group.items.find((entry) => entry.to === route.path);
    if (!item) continue;
    const trail = group.title && group.title !== item.title ? [{ title: group.title }] : [];
    return [...trail, { title: item.title, to: item.to }].map((crumb, index, all) => ({
      ...crumb,
      disabled: index === all.length - 1,
    }));
  }
  return [];
});
</script>

<template>
  <VBreadcrumbs
    v-if="items.length > 1"
    class="mb-3 px-0 text-xs font-semibold text-ink-mute"
    :items="items"
  />
</template>
