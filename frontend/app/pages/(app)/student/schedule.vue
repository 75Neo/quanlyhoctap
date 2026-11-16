<script setup lang="ts">
import { CalendarDays, FileCheck2, RefreshCw } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import {
  EXAM_STATUS,
  EXAM_TYPE_LABELS,
  type ExamScheduleStatus,
  type ExamType,
} from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import AppTabs from "@/components/ui/AppTabs.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import WeekTimetable from "@/components/WeekTimetable.vue";
import { useLessonPeriods, useRooms } from "@/composables/useCatalog";
import { useQueryTab } from "@/composables/useQueryTab";
import { useWeek } from "@/composables/useWeek";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { formatDate, formatPeriods, isoDate } from "@/utils/format";

definePage({ meta: { roles: ["STUDENT"], title: "Lịch học và lịch thi" } });

const tabs = [
  { value: "classes", title: "Lịch học", icon: CalendarDays },
  { value: "exams", title: "Lịch thi", icon: FileCheck2 },
];
const tab = useQueryTab(tabs.map((item) => item.value));
const week = useWeek();
const rooms = useRooms();
const periods = useLessonPeriods();

const classes = useQuery({
  key: () => ["my", "schedule", "classes", week.from.value],
  staleTime: 60_000,
  enabled: () => tab.value === "classes",
  query: () =>
    unwrap(
      api.GET("/my/schedules/classes", {
        params: { query: { from_date: week.from.value, to_date: week.to.value } },
      }),
    ),
});

const examRange = (() => {
  const start = new Date();
  const end = new Date();
  end.setDate(end.getDate() + 90);
  return { from_date: isoDate(start), to_date: isoDate(end) };
})();
const exams = useQuery({
  key: ["my", "schedule", "exams", examRange.from_date],
  staleTime: 60_000,
  enabled: () => tab.value === "exams",
  query: () => unwrap(api.GET("/my/schedules/exams", { params: { query: examRange } })),
});

const classFailure = computed(() =>
  classes.error.value ? describeFailure(classes.error.value) : null,
);
const examFailure = computed(() => (exams.error.value ? describeFailure(exams.error.value) : null));

const examHeaders = [
  { title: "Ngày thi", key: "date" },
  { title: "Lớp", key: "class_code" },
  { title: "Kỳ thi", key: "exam_type" },
  { title: "Thời gian", key: "periods" },
  { title: "Phòng", key: "room_id" },
  { title: "Trạng thái", key: "status" },
];

function examTime(start: number, end: number) {
  const from = periods.byId.value.get(start)?.start_time;
  const to = periods.byId.value.get(end)?.end_time;
  return `${formatPeriods(start, end)}${from && to ? ` (${from.slice(0, 5)}–${to.slice(0, 5)})` : ""}`;
}
</script>

<template>
  <div>
    <PageHeader
      description="Lịch học theo tuần của các lớp bạn đã đăng ký và lịch thi trong 90 ngày tới."
      eyebrow="Học tập"
      title="Lịch học và lịch thi"
    />
    <AppTabs v-model="tab" :tabs="tabs" />

    <DataPanel
      v-if="tab === 'classes'"
      :icon="CalendarDays"
      :subtitle="`${classes.data.value?.length ?? 0} buổi trong tuần`"
      title="Lịch học"
    >
      <template #actions>
        <AppButton
          :loading="classes.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="classes.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <WeekTimetable
        :events="classes.data.value ?? []"
        :failure="classFailure"
        :loading="classes.isLoading.value"
        :week="week"
        @retry="classes.refetch()"
      />
    </DataPanel>

    <DataPanel
      v-else
      :icon="FileCheck2"
      :subtitle="`${exams.data.value?.length ?? 0} lịch thi sắp tới`"
      title="Lịch thi"
    >
      <template #actions>
        <AppButton
          :loading="exams.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="exams.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <AppTable
        :empty-icon="FileCheck2"
        empty-title="Không có lịch thi trong 90 ngày tới"
        :failure="examFailure"
        :headers="examHeaders"
        :items="exams.data.value ?? []"
        :loading="exams.isLoading.value"
        @retry="exams.refetch()"
      >
        <template #item.date="{ item }"
          ><span class="text-ink font-bold whitespace-nowrap">{{
            formatDate(item.date)
          }}</span></template
        >
        <template #item.exam_type="{ item }">{{
          EXAM_TYPE_LABELS[item.exam_type as ExamType] ?? "—"
        }}</template>
        <template #item.periods="{ item }">{{
          examTime(item.start_period_no, item.end_period_no)
        }}</template>
        <template #item.room_id="{ item }">{{ rooms.label(item.room_id) }}</template>
        <template #item.status="{ item }"
          ><StatusChip :status="EXAM_STATUS[item.status as ExamScheduleStatus]"
        /></template>
      </AppTable>
    </DataPanel>
  </div>
</template>
