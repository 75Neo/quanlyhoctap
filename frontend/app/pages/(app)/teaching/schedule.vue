<script setup lang="ts">
import { CalendarDays, RefreshCw } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import WeekTimetable from "@/components/WeekTimetable.vue";
import { useWeek } from "@/composables/useWeek";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";

definePage({ meta: { roles: ["LECTURER"], title: "Lịch giảng dạy" } });

const week = useWeek();
const query = useQuery({
  key: () => ["teaching", "schedule", week.from.value, week.to.value],
  staleTime: 60_000,
  query: () =>
    unwrap(
      api.GET("/my/schedules/teaching", {
        params: { query: { from_date: week.from.value, to_date: week.to.value } },
      }),
    ),
});
const events = computed(() => query.data.value ?? []);
const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
</script>

<template>
  <div>
    <PageHeader
      description="Các buổi dạy theo lịch học của những lớp bạn được phân công. Chọn một buổi để mở lớp."
      eyebrow="Giảng dạy"
      title="Lịch giảng dạy"
    />
    <DataPanel
      :icon="CalendarDays"
      :subtitle="`${events.length} buổi trong tuần`"
      title="Lịch theo tuần"
    >
      <template #actions>
        <AppButton
          :loading="query.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="query.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <WeekTimetable
        :events="events"
        :failure="failure"
        :link="(event) => `/teaching/classes/${event.course_class_id}`"
        :loading="query.isLoading.value"
        :week="week"
        @retry="query.refetch()"
      />
    </DataPanel>
  </div>
</template>
