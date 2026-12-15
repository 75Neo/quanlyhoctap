<script setup lang="ts">
import { CalendarDays, ChevronLeft, ChevronRight } from "@lucide/vue";
import { computed } from "vue";

import { EXAM_TYPE_LABELS, type CalendarEvent, type ExamType } from "#shared/types/scheduling";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useLessonPeriods, useRooms } from "@/composables/useCatalog";
import type { useWeek } from "@/composables/useWeek";
import { formatDate, formatPeriods, isoDate } from "@/utils/format";

const props = withDefaults(
  defineProps<{
    week: ReturnType<typeof useWeek>;
    events: CalendarEvent[];
    loading?: boolean;
    failure?: string | null;
    link?: (event: CalendarEvent) => string | undefined;
    emptyTitle?: string;
  }>(),
  { loading: false, failure: null, link: undefined, emptyTitle: "Không có lịch trong tuần này" },
);
defineEmits<{ retry: [] }>();

const rooms = useRooms();
const periods = useLessonPeriods();
const today = isoDate(new Date());
const WEEKDAY = new Intl.DateTimeFormat("vi-VN", { weekday: "long" });

const groups = computed(() =>
  props.week.days.value.map((day) => {
    const date = isoDate(day);
    return {
      date,
      label: WEEKDAY.format(day),
      events: props.events
        .filter((event) => event.date === date)
        .sort((a, b) => a.start_period_no - b.start_period_no),
    };
  }),
);

function time(event: CalendarEvent) {
  const start = periods.byId.value.get(event.start_period_no)?.start_time;
  const end = periods.byId.value.get(event.end_period_no)?.end_time;
  return start && end ? `${start.slice(0, 5)}–${end.slice(0, 5)}` : "";
}

function badge(event: CalendarEvent) {
  if (event.kind === "EXAM") {
    return {
      label: `Thi ${EXAM_TYPE_LABELS[event.exam_type as ExamType]?.toLowerCase() ?? ""}`.trim(),
      tone: "bg-amber-soft text-warning",
    };
  }
  if (event.status === "CANCELLED") return { label: "Nghỉ", tone: "bg-error/10 text-error" };
  if (event.status === "COMPLETED") return { label: "Đã học", tone: "bg-brand-50 text-brand-700" };
  return { label: "Lịch học", tone: "bg-brand-50 text-brand-700" };
}
</script>

<template>
  <div>
    <div
      class="border-line flex flex-wrap items-center justify-between gap-3 border-b px-5 py-3 sm:px-7"
    >
      <p class="text-ink text-sm font-bold">
        Tuần {{ formatDate(week.from.value) }} – {{ formatDate(week.to.value) }}
      </p>
      <div class="flex items-center gap-1">
        <AppButton
          aria-label="Tuần trước"
          :icon="ChevronLeft"
          size="small"
          @click="week.previous()"
          tone="text"
        />
        <AppButton :disabled="week.isCurrent.value" size="small" @click="week.today()" tone="tonal"
          >Tuần này</AppButton
        >
        <AppButton
          aria-label="Tuần sau"
          :icon="ChevronRight"
          size="small"
          @click="week.next()"
          tone="text"
        />
      </div>
    </div>

    <ErrorState v-if="failure" :title="failure" @retry="$emit('retry')" />
    <EmptyState
      v-else-if="!events.length"
      description="Dùng các nút phía trên để xem tuần khác."
      :icon="CalendarDays"
      :loading="loading"
      :title="emptyTitle"
    />
    <ol v-else class="bg-line grid gap-px md:grid-cols-7" aria-label="Lịch theo tuần">
      <li
        v-for="group in groups"
        :key="group.date"
        class="bg-card min-h-36 p-3"
        :class="group.date === today ? 'bg-brand-50/60' : ''"
      >
        <p
          class="text-[11px] font-extrabold tracking-[0.1em] uppercase"
          :class="group.date === today ? 'text-brand-700' : 'text-ink-mute'"
        >
          {{ group.label }}
        </p>
        <p class="text-ink-soft mb-2 text-xs">{{ formatDate(group.date) }}</p>
        <ul class="flex flex-col gap-2">
          <li v-for="event in group.events" :key="`${event.kind}-${event.id}-${event.date}`">
            <component
              :is="link?.(event) ? 'RouterLink' : 'div'"
              class="border-line bg-card text-ink block rounded-xl border p-2.5 text-xs no-underline transition-shadow hover:shadow-[0_8px_24px_-16px_rgb(31_96_91/0.5)]"
              :class="event.status === 'CANCELLED' ? 'opacity-60' : ''"
              :to="link?.(event)"
            >
              <span
                class="inline-block rounded-full px-2 py-0.5 text-[10px] font-bold"
                :class="badge(event).tone"
              >
                {{ badge(event).label }}
              </span>
              <p
                class="text-ink mt-1.5 font-extrabold"
                :class="event.status === 'CANCELLED' ? 'line-through' : ''"
              >
                {{ event.class_code }}
              </p>
              <p class="text-ink-soft">
                {{ formatPeriods(event.start_period_no, event.end_period_no) }}
                <span v-if="time(event)">· {{ time(event) }}</span>
              </p>
              <p class="text-ink-soft">Phòng {{ rooms.label(event.room_id) }}</p>
              <p v-if="event.topic" class="text-ink-mute mt-1 line-clamp-2">{{ event.topic }}</p>
            </component>
          </li>
        </ul>
      </li>
    </ol>
  </div>
</template>
