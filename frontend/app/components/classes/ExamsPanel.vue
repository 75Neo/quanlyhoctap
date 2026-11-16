<script setup lang="ts">
import { FileCheck2, Plus } from "@lucide/vue";
import { computed } from "vue";

import type { components } from "#shared/types/api";
import { EXAM_STATUS, EXAM_TYPE_LABELS, type ExamSchedule } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useLessonPeriods, useRooms } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useFullList } from "@/composables/useFullList";
import { api } from "@/utils/api";
import { ensure, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDate, formatPeriods } from "@/utils/format";

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy phòng hoặc tiết học.",
  409: "Lịch thi bị trùng phòng hoặc lớp đã có lịch thi loại này.",
  422: "Tiết kết thúc phải sau tiết bắt đầu.",
};

const props = defineProps<{ classId: string; canWrite: boolean }>();

const rooms = useRooms();
const periods = useLessonPeriods();
const list = useFullList(
  () => ["exam-schedules", props.classId],
  (page) =>
    unwrap(
      api.GET("/exam-schedules", {
        params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: props.classId } },
      }),
    ),
);
const items = computed(() =>
  [...list.items.value].sort((a, b) => a.exam_date.localeCompare(b.exam_date)),
);

const headers = [
  { title: "Kỳ thi", key: "type" },
  { title: "Ngày thi", key: "exam_date" },
  { title: "Tiết", key: "periods" },
  { title: "Phòng", key: "room_id" },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields = computed<FormField[]>(() => [
  {
    key: "type",
    label: "Loại kỳ thi",
    type: "select",
    items: choices(EXAM_TYPE_LABELS),
    default: "FINAL",
  },
  { key: "exam_date", label: "Ngày thi", type: "date" },
  { key: "start_period_no", label: "Từ tiết", type: "select", items: periods.options.value },
  { key: "end_period_no", label: "Đến tiết", type: "select", items: periods.options.value },
  {
    key: "room_id",
    label: "Phòng thi",
    type: "select",
    searchable: true,
    items: rooms.options.value,
  },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(EXAM_STATUS),
    default: "SCHEDULED",
  },
]);

const crud = useCrud<ExamSchedule>(["exam-schedules"], ["schedules"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/exam-schedules/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateExamScheduleBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật lịch thi.";
  }
  await ensure(
    api.POST("/exam-schedules", {
      body: {
        ...(values as Omit<Schemas["CreateExamScheduleBody"], "course_class_id">),
        course_class_id: props.classId,
      },
    }),
    MESSAGES,
  );
  return "Đã tạo lịch thi.";
}

function remove(item: ExamSchedule) {
  crud.remove({
    title: "Xoá lịch thi",
    message: `Xoá lịch thi ${EXAM_TYPE_LABELS[item.type].toLowerCase()} ngày ${formatDate(item.exam_date)}?`,
    done: "Đã xoá lịch thi.",
    action: () =>
      ensure(api.DELETE("/exam-schedules/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <DataPanel :icon="FileCheck2" :subtitle="`${items.length} lịch thi`" title="Lịch thi">
    <template v-if="canWrite" #actions>
      <AppButton :prepend-icon="Plus" size="small" @click="crud.create()" tone="tonal"
        >Tạo lịch thi</AppButton
      >
    </template>
    <AppTable
      :empty-icon="FileCheck2"
      empty-title="Chưa có lịch thi"
      :failure="list.failure.value"
      :headers="headers"
      :items="items"
      :loading="list.isLoading.value"
      @retry="list.refetch()"
    >
      <template #item.type="{ item }"
        ><span class="text-ink font-semibold">{{ EXAM_TYPE_LABELS[item.type] }}</span></template
      >
      <template #item.exam_date="{ item }">{{ formatDate(item.exam_date) }}</template>
      <template #item.periods="{ item }">{{
        formatPeriods(item.start_period_no, item.end_period_no)
      }}</template>
      <template #item.room_id="{ item }">{{ rooms.label(item.room_id) }}</template>
      <template #item.status="{ item }"><StatusChip :status="EXAM_STATUS[item.status]" /></template>
      <template #item.actions="{ item }">
        <RowActions
          v-if="canWrite"
          :name="`lịch thi ${formatDate(item.exam_date)}`"
          @edit="crud.edit(item)"
          @remove="remove(item)"
        />
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa lịch thi"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Tạo lịch thi"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
