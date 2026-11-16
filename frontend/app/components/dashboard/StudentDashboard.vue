<script setup lang="ts">
import { Bell, ChartNoAxesColumn, FileCheck2, Route } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import StatTiles from "@/components/dashboard/StatTiles.vue";
import TodayAgenda from "@/components/dashboard/TodayAgenda.vue";
import { useUnreadCount } from "@/composables/useUnreadCount";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { formatNumber, isoDate } from "@/utils/format";

const today = isoDate(new Date());
const inWeek = isoDate(new Date(Date.now() + 7 * 86_400_000));
const unread = useUnreadCount();

const agenda = useQuery({
  key: ["my", "schedule", "today", today],
  query: () =>
    unwrap(
      api.GET("/my/schedules/classes", { params: { query: { from_date: today, to_date: today } } }),
    ),
});
const exams = useQuery({
  key: ["my", "schedule", "exams", "week", today],
  query: () =>
    unwrap(
      api.GET("/my/schedules/exams", { params: { query: { from_date: today, to_date: inWeek } } }),
    ),
});
const summary = useQuery({
  key: ["my", "academic-summary", "all"],
  query: () => unwrap(api.GET("/my/academic-summary")),
});
const progress = useQuery({
  key: ["my", "learning-progress"],
  query: () => unwrap(api.GET("/my/learning-progress")),
});

const stats = computed(() => [
  {
    label: "GPA tích luỹ",
    value: summary.data.value?.gpa_4 ? formatNumber(summary.data.value.gpa_4) : "—",
    hint: `${summary.data.value?.earned_credits ?? 0} tín chỉ đạt`,
    icon: ChartNoAxesColumn,
    to: "/student/results",
  },
  {
    label: "Tiến độ",
    value: progress.data.value
      ? `${formatNumber(progress.data.value.completion_percentage)}%`
      : "—",
    hint: progress.data.value
      ? `Còn ${progress.data.value.remaining_credits} tín chỉ`
      : "Chưa có chương trình",
    icon: Route,
    to: "/student/progress",
  },
  {
    label: "Thi 7 ngày tới",
    value: exams.data.value?.length ?? "—",
    icon: FileCheck2,
    to: "/student/schedule?tab=exams",
  },
  { label: "Chưa đọc", value: unread.value, hint: "thông báo", icon: Bell, to: "/notifications" },
]);
const failure = computed(() => (agenda.error.value ? describeFailure(agenda.error.value) : null));
</script>

<template>
  <div class="grid gap-8">
    <StatTiles :stats="stats" />
    <TodayAgenda
      :events="agenda.data.value ?? []"
      :failure="failure"
      :loading="agenda.isLoading.value"
      title="Lịch học hôm nay"
      @retry="agenda.refetch()"
    />
  </div>
</template>
