<script setup lang="ts">
import { CalendarDays, Plus } from "@lucide/vue";
import { computed } from "vue";

import type { components } from "#shared/types/api";
import { DAYS_OF_WEEK, type ClassSchedule } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import { useLessonPeriods, useRooms } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useFullList } from "@/composables/useFullList";
import { api } from "@/utils/api";
import { ensure, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import type { FormField, FormValues } from "@/utils/form";
import { formatDate, formatPeriods } from "@/utils/format";

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy lịch học, phòng hoặc tiết học.",
  409: "Lịch học bị trùng phòng hoặc đang có buổi học tham chiếu.",
  422: "Tiết kết thúc phải sau tiết bắt đầu và thời gian phải nằm trong học kỳ.",
};

const props = defineProps<{
  classId: string;
  canWrite: boolean;
  defaultDates?: { start: string; end: string };
}>();

const rooms = useRooms();
const periods = useLessonPeriods();
const list = useFullList(
  () => ["class-schedules", props.classId],
  (page) =>
    unwrap(
      api.GET("/class-schedules", {
        params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: props.classId } },
      }),
    ),
);
const items = computed(() =>
  [...list.items.value].sort(
    (a, b) => a.day_of_week - b.day_of_week || a.start_period_no - b.start_period_no,
  ),
);

const headers = [
  { title: "Thứ", key: "day_of_week" },
  { title: "Tiết", key: "periods" },
  { title: "Phòng", key: "room_id" },
  { title: "Áp dụng", key: "dates" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const dayOptions = Object.entries(DAYS_OF_WEEK).map(([value, title]) => ({
  title,
  value: Number(value),
}));
const fields = computed<FormField[]>(() => [
  { key: "day_of_week", label: "Thứ", type: "select", items: dayOptions },
  { key: "room_id", label: "Phòng", type: "select", searchable: true, items: rooms.options.value },
  { key: "start_period_no", label: "Từ tiết", type: "select", items: periods.options.value },
  { key: "end_period_no", label: "Đến tiết", type: "select", items: periods.options.value },
  { key: "start_date", label: "Từ ngày", type: "date" },
  { key: "end_date", label: "Đến ngày", type: "date" },
]);
const initial = computed(() => ({
  start_date: props.defaultDates?.start,
  end_date: props.defaultDates?.end,
}));

const crud = useCrud<ClassSchedule>(["class-schedules"], ["schedules"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/class-schedules/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateClassScheduleBody"],
      }),
      MESSAGES,
    );
    return "Đã điều chỉnh lịch học.";
  }
  await ensure(
    api.POST("/class-schedules", {
      body: {
        ...(values as Omit<Schemas["CreateClassScheduleBody"], "course_class_id">),
        course_class_id: props.classId,
      },
    }),
    MESSAGES,
  );
  return "Đã thêm lịch học.";
}

function remove(item: ClassSchedule) {
  crud.remove({
    title: "Xoá lịch học",
    message: `Xoá lịch ${DAYS_OF_WEEK[item.day_of_week]}, ${formatPeriods(item.start_period_no, item.end_period_no)}?`,
    done: "Đã xoá lịch học.",
    action: () =>
      ensure(api.DELETE("/class-schedules/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <DataPanel
    :icon="CalendarDays"
    :subtitle="`${items.length} buổi mỗi tuần`"
    title="Lịch học hằng tuần"
  >
    <template v-if="canWrite" #actions>
      <AppButton :prepend-icon="Plus" size="small" @click="crud.create()" tone="tonal"
        >Thêm lịch</AppButton
      >
    </template>
    <AppTable
      :empty-icon="CalendarDays"
      empty-title="Lớp chưa có lịch học"
      :failure="list.failure.value"
      :headers="headers"
      :items="items"
      :loading="list.isLoading.value"
      @retry="list.refetch()"
    >
      <template #item.day_of_week="{ item }"
        ><span class="text-ink font-semibold">{{ DAYS_OF_WEEK[item.day_of_week] }}</span></template
      >
      <template #item.periods="{ item }">{{
        formatPeriods(item.start_period_no, item.end_period_no)
      }}</template>
      <template #item.room_id="{ item }">{{ rooms.label(item.room_id) }}</template>
      <template #item.dates="{ item }">
        <span class="whitespace-nowrap"
          >{{ formatDate(item.start_date) }} – {{ formatDate(item.end_date) }}</span
        >
      </template>
      <template #item.actions="{ item }">
        <RowActions
          v-if="canWrite"
          :name="`lịch ${DAYS_OF_WEEK[item.day_of_week]}`"
          @edit="crud.edit(item)"
          @remove="remove(item)"
        />
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Điều chỉnh lịch học"
      :fields="fields"
      :initial="initial"
      :item="crud.editing.value"
      :save="save"
      title="Thêm lịch học"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
