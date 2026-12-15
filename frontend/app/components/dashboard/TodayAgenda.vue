<script setup lang="ts">
import { CalendarCheck } from "@lucide/vue";
import { VChip } from "vuetify/components/VChip";
import { VDivider } from "vuetify/components/VDivider";
import { VList, VListItem, VListItemSubtitle, VListItemTitle } from "vuetify/components/VList";

import type { CalendarEvent } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import { useLessonPeriods, useRooms } from "@/composables/useCatalog";
import { formatPeriods } from "@/utils/format";

withDefaults(
  defineProps<{
    title: string;
    events: CalendarEvent[];
    loading?: boolean;
    failure?: string | null;
    link?: (event: CalendarEvent) => string;
    emptyTitle?: string;
  }>(),
  { loading: false, failure: null, link: undefined, emptyTitle: "Hôm nay không có lịch" },
);
defineEmits<{ retry: [] }>();

const rooms = useRooms();
const periods = useLessonPeriods();

function time(event: CalendarEvent) {
  const start = periods.byId.value.get(event.start_period_no)?.start_time;
  return start ? start.slice(0, 5) : "";
}
</script>

<template>
  <DataPanel :icon="CalendarCheck" :subtitle="`${events.length} buổi`" :title="title">
    <ErrorState v-if="failure" :title="failure" @retry="$emit('retry')" />
    <EmptyState
      v-else-if="!events.length"
      :icon="CalendarCheck"
      :loading="loading"
      :title="emptyTitle"
    />
    <VList v-else class="py-0" lines="two">
      <template v-for="(event, index) in events" :key="`${event.kind}-${event.id}`">
        <VDivider v-if="index > 0" />
        <VListItem
          class="px-5 py-3 sm:px-7"
          :class="event.status === 'CANCELLED' ? 'opacity-60' : ''"
          :to="link?.(event)"
        >
          <template #prepend>
            <span class="text-brand-700 mr-4 w-14 text-lg font-extrabold">{{
              time(event) || "—"
            }}</span>
          </template>
          <VListItemTitle
            class="text-ink flex items-center gap-2 font-bold"
            :class="event.status === 'CANCELLED' ? 'line-through' : ''"
          >
            {{ event.class_code }}
            <VChip
              v-if="event.kind === 'EXAM'"
              class="bg-amber-soft text-warning font-bold"
              size="x-small"
              variant="flat"
            >
              Thi
            </VChip>
            <VChip
              v-if="event.status === 'CANCELLED'"
              class="text-error font-bold"
              size="x-small"
              variant="tonal"
            >
              Nghỉ
            </VChip>
          </VListItemTitle>
          <VListItemSubtitle class="text-ink-mute text-xs opacity-100">
            {{ formatPeriods(event.start_period_no, event.end_period_no) }} · Phòng
            {{ rooms.label(event.room_id) }}
            <template v-if="event.topic"> · {{ event.topic }}</template>
          </VListItemSubtitle>
        </VListItem>
      </template>
    </VList>
  </DataPanel>
</template>
