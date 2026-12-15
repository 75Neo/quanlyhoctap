<script setup lang="ts" generic="T">
import {
  ArrowDown,
  ArrowUp,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
} from "@lucide/vue";
import type { LucideIcon } from "@lucide/vue";
import { computed } from "vue";
import { VDataTableServer } from "vuetify/components/VDataTable";
import { VPagination } from "vuetify/components/VPagination";
import { VSelect } from "vuetify/components/VSelect";

import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";

interface Header {
  title: string;
  key: string;
  sortable?: boolean;
  align?: "start" | "center" | "end";
}

const page = defineModel<number>("page", { required: true });
const limit = defineModel<number>("limit", { required: true });

const props = withDefaults(
  defineProps<{
    headers: Header[];
    items: T[];
    total: number;
    loading?: boolean;
    limitOptions?: number[];
    failure?: string | null;
    emptyTitle?: string;
    emptyDescription?: string;
    emptyIcon?: LucideIcon;
    itemValue?: string;
  }>(),
  {
    loading: false,
    limitOptions: () => [10, 20, 50, 100],
    failure: null,
    emptyTitle: "Chưa có dữ liệu",
    emptyDescription: undefined,
    emptyIcon: undefined,
    itemValue: "id",
  },
);

defineEmits<{ retry: [] }>();

type Slots = { [K in `item.${string}`]?: (props: { item: T }) => unknown } & {
  "no-data"?: (props: { loading: boolean }) => unknown;
};

const slots = defineSlots<Slots>();
const slotNames = computed(
  () => Object.keys(slots).filter((name) => name.startsWith("item.")) as `item.${string}`[],
);

const pages = computed(() => Math.max(1, Math.ceil(props.total / limit.value)));
const range = computed(() => {
  if (props.total === 0) return "0 kết quả";
  const start = (page.value - 1) * limit.value + 1;
  return `${start}–${Math.min(page.value * limit.value, props.total)} trên ${props.total}`;
});

function onLimit(value: number) {
  limit.value = value;
  page.value = 1;
}
</script>

<template>
  <VDataTableServer
    class="text-ink bg-transparent text-[13px]"
    :header-props="{
      class: 'bg-canvas text-[10px] font-extrabold tracking-[0.12em] text-ink-mute uppercase',
    }"
    hide-default-footer
    hover
    :headers="headers"
    :items="items"
    :items-length="total"
    :items-per-page="limit"
    :item-value="itemValue"
    :loading="loading && items.length > 0"
    :page="page"
    :sort-asc-icon="ArrowUp"
    :sort-desc-icon="ArrowDown"
  >
    <template v-for="name in slotNames" #[name]="slotProps">
      <slot :name="name" v-bind="slotProps as { item: T }" />
    </template>
    <template #no-data>
      <slot name="no-data" :loading="loading">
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
      </slot>
    </template>
  </VDataTableServer>

  <div
    class="border-line flex flex-wrap items-center justify-between gap-4 border-t px-5 py-3 sm:px-7"
  >
    <div class="text-ink-mute flex items-center gap-3 text-xs">
      <span>Mỗi trang</span>
      <VSelect
        class="w-24"
        color="primary"
        density="compact"
        hide-details
        :items="limitOptions"
        :menu-icon="ChevronDown"
        :model-value="limit"
        rounded="lg"
        variant="outlined"
        @update:model-value="onLimit"
      />
      <span>{{ range }}</span>
    </div>
    <VPagination
      v-model="page"
      active-color="primary"
      density="comfortable"
      :first-icon="ChevronsLeft"
      :last-icon="ChevronsRight"
      :length="pages"
      :next-icon="ChevronRight"
      :prev-icon="ChevronLeft"
      rounded="lg"
      show-first-last-page
      :total-visible="5"
    />
  </div>
</template>
