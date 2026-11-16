<script setup lang="ts">
import { Bell, BookCopy, CalendarDays, ClipboardCheck } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import StatTiles from "@/components/dashboard/StatTiles.vue";
import TodayAgenda from "@/components/dashboard/TodayAgenda.vue";
import { useMyClasses } from "@/composables/useMyClasses";
import { useUnreadCount } from "@/composables/useUnreadCount";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { isoDate } from "@/utils/format";

const today = isoDate(new Date());
const unread = useUnreadCount();
const classes = useMyClasses();
const agenda = useQuery({
  key: ["teaching", "schedule", today, today],
  query: () =>
    unwrap(
      api.GET("/my/schedules/teaching", {
        params: { query: { from_date: today, to_date: today } },
      }),
    ),
});

const stats = computed(() => [
  {
    label: "Lớp phụ trách",
    value: classes.items.value.length,
    icon: BookCopy,
    to: "/teaching/classes",
  },
  {
    label: "Đang mở",
    value: classes.items.value.filter((item) => item.status === "OPEN").length,
    icon: CalendarDays,
    to: "/teaching/classes",
  },
  {
    label: "Chờ chốt điểm",
    value: classes.items.value.filter(
      (item) => item.status === "CLOSED" && item.grading_status === "DRAFT",
    ).length,
    icon: ClipboardCheck,
    to: "/teaching/classes",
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
      :link="(event) => `/teaching/classes/${event.course_class_id}?tab=attendance`"
      :loading="agenda.isLoading.value"
      title="Lịch dạy hôm nay"
      @retry="agenda.refetch()"
    />
  </div>
</template>
