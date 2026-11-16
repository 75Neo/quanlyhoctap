<script setup lang="ts">
import { Search } from "@lucide/vue";
import { onKeyStroke } from "@vueuse/core";
import { computed, ref, useTemplateRef } from "vue";
import { useRouter } from "vue-router";
import { VAutocomplete } from "vuetify/components/VAutocomplete";
import { VListItem } from "vuetify/components/VList";

import { useSessionStore } from "@/stores/session";
import { navigationFor } from "@/utils/navigation";

const router = useRouter();
const session = useSessionStore();
const field = useTemplateRef<VAutocomplete>("field");
const selected = ref<string | null>(null);
const search = ref("");

const items = computed(() =>
  (session.role ? navigationFor(session.role, session.isLocked) : []).flatMap((group) =>
    group.items.map((item) => ({ ...item, group: group.title ?? "Không gian làm việc" })),
  ),
);

const fold = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .replace(/đ/gi, "d")
    .toLowerCase();
const filter = (value: string, query: string) => fold(value).includes(fold(query.trim()));

async function go(to: string | null) {
  if (!to) return;
  await router.push(to);
  selected.value = null;
  search.value = "";
  if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
}

onKeyStroke(
  (event) => (event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k",
  (event) => {
    event.preventDefault();
    field.value?.focus();
  },
);
</script>

<template>
  <VAutocomplete
    ref="field"
    v-model="selected"
    v-model:search="search"
    aria-label="Tìm nhanh chức năng"
    auto-select-first
    class="[&_.v-field]:bg-canvas [&_.v-field]:rounded-full"
    color="primary"
    :custom-filter="filter"
    density="compact"
    hide-details
    item-title="title"
    item-value="to"
    :items="items"
    menu-icon=""
    :menu-props="{ maxHeight: 360 }"
    no-data-text="Không có chức năng phù hợp"
    placeholder="Tìm nhanh chức năng…"
    :prepend-inner-icon="Search"
    variant="outlined"
    @update:model-value="go"
  >
    <template #append-inner>
      <kbd
        class="border-line bg-card text-ink-mute hidden rounded-md border px-1.5 py-0.5 font-sans text-[10px] font-bold whitespace-nowrap lg:inline"
      >
        Ctrl K
      </kbd>
    </template>
    <template #item="{ props: itemProps, item }">
      <VListItem v-bind="itemProps" :subtitle="item.group" class="text-sm">
        <template #prepend>
          <component
            :is="item.icon"
            aria-hidden="true"
            class="text-brand-500 mr-3"
            :size="18"
            :stroke-width="1.8"
          />
        </template>
      </VListItem>
    </template>
  </VAutocomplete>
</template>
