<script setup lang="ts" generic="T">
import type { LucideIcon } from "@lucide/vue";
import { ArrowDown, ArrowUp } from "@lucide/vue";
import { computed } from "vue";
import { VDataTable } from "vuetify/components/VDataTable";

import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";

interface Header {
  title: string;
  key: string;
  sortable?: boolean;
  align?: "start" | "center" | "end";
}

withDefaults(
  defineProps<{
    headers: Header[];
    items: T[];
    loading?: boolean;
    failure?: string | null;
    emptyTitle?: string;
    emptyDescription?: string;
    emptyIcon?: LucideIcon;
    itemValue?: string;
  }>(),
  {
    loading: false,
    failure: null,
    emptyTitle: "Chưa có dữ liệu",
    emptyDescription: undefined,
    emptyIcon: undefined,
    itemValue: "id",
  },
);
defineEmits<{ retry: [] }>();

type Slots = { [K in `item.${string}`]?: (props: { item: T }) => unknown };
const slots = defineSlots<Slots>();
const slotNames = computed(() => Object.keys(slots) as (keyof Slots)[]);
</script>

<template>
  <VDataTable
    class="text-ink bg-transparent text-[13px]"
    :header-props="{
      class: 'bg-canvas text-[10px] font-extrabold tracking-[0.12em] text-ink-mute uppercase',
    }"
    hide-default-footer
    hover
    :headers="headers"
    :item-value="itemValue"
    :items="items"
    :items-per-page="-1"
    :loading="loading && items.length > 0"
    :sort-asc-icon="ArrowUp"
    :sort-desc-icon="ArrowDown"
  >
    <template v-for="name in slotNames" #[name]="slotProps">
      <slot :name="name" v-bind="slotProps as { item: T }" />
    </template>
    <template #no-data>
      <ErrorState
        v-if="failure && !loading"
        description="Không tải được dữ liệu."
        :title="failure"
        @retry="$emit('retry')"
      />
      <EmptyState
        v-else
        :description="emptyDescription"
        :icon="emptyIcon"
        :loading="loading"
        :title="emptyTitle"
      />
    </template>
  </VDataTable>
</template>
