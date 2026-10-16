<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";
import { navigationFor } from "@/constants/navigation";
import { useSessionStore } from "@/stores/session";

interface Crumb {
  title: string;
  to?: string;
}

const route = useRoute();
const session = useSessionStore();

/**
 * Derived from `constants/navigation.ts` so a page never has to repeat its own
 * name a second time just to feed the breadcrumb.
 */
const crumbs = computed<Crumb[]>(() => {
  for (const group of navigationFor(session.role)) {
    const item = group.items.find((entry) => entry.to === route.path);
    if (!item) continue;

    const trail: Crumb[] = [];
    if (group.title) trail.push({ title: group.title });
    trail.push({ title: item.title, to: item.to });
    return trail;
  }

  return [];
});

const items = computed(() =>
  crumbs.value.map((crumb, index) => ({
    title: crumb.title,
    to: crumb.to,
    disabled: index === crumbs.value.length - 1,
  })),
);
</script>

<template>
  <v-breadcrumbs v-if="crumbs.length" :items="items" class="mb-2 px-0" />
</template>
