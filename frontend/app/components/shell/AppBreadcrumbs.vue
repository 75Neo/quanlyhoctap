<script setup lang="ts">
import { ChevronRight } from "@lucide/vue";
import { computed } from "vue";
import { useRoute } from "vue-router";
import { VBreadcrumbs } from "vuetify/components/VBreadcrumbs";

import { useSessionStore } from "@/stores/session";
import { matchNavigation } from "@/utils/navigation";

const props = withDefaults(defineProps<{ inline?: boolean }>(), { inline: false });

const route = useRoute();
const session = useSessionStore();

const match = computed(() =>
  session.role ? matchNavigation(session.role, session.isLocked, route.path) : null,
);

const items = computed(() => {
  if (!match.value) return route.meta.title ? [{ title: route.meta.title, disabled: true }] : [];
  const { group, item } = match.value;
  const trail: { title: string; to?: string }[] = [];
  if (group.title && group.title !== item.title) trail.push({ title: group.title });
  trail.push({ title: item.title, to: item.to });
  if (route.path !== item.to && route.meta.title && route.meta.title !== item.title) {
    trail.push({ title: route.meta.title });
  }
  return trail.map((crumb, index, all) => ({ ...crumb, disabled: index === all.length - 1 }));
});

const visible = computed(() => items.value.length > (props.inline ? 0 : 1));
</script>

<template>
  <VBreadcrumbs
    v-if="visible"
    :class="
      inline
        ? 'text-ink-mute [&_.v-breadcrumbs-item--disabled]:text-ink min-w-0 flex-nowrap p-0 text-sm font-semibold [&_.v-breadcrumbs-item--disabled]:font-extrabold [&_.v-breadcrumbs-item--disabled]:opacity-100'
        : 'text-ink-mute mb-3 px-0 text-xs font-semibold'
    "
    :items="items"
  >
    <template #divider>
      <ChevronRight aria-hidden="true" :size="14" />
    </template>
  </VBreadcrumbs>
</template>
