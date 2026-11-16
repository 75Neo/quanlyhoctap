<script setup lang="ts">
import { NotebookTabs, Plus } from "@lucide/vue";
import { computed } from "vue";

import type { components } from "#shared/types/api";
import { DAYS_OF_WEEK, SESSION_STATUS, type ClassSession } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useLecturers, useLessonPeriods, useRooms } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useFullList } from "@/composables/useFullList";
import { api } from "@/utils/api";
import { ensure, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDate, formatPeriods } from "@/utils/format";

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy lịch học, giảng viên hoặc phòng.",
  409: "Buổi học bị trùng hoặc đã có điểm danh.",
  422: "Giảng viên phải được phân công cho lớp và ngày học phải khớp lịch học.",
};

const props = defineProps<{ classId: string; canWrite: boolean }>();

const rooms = useRooms();
const periods = useLessonPeriods();
const lecturers = useLecturers();
const key = (name: string) => () => [name, props.classId];
const query = (page: number) => ({ page, limit: MAX_PAGE_SIZE, course_class_id: props.classId });

const sessions = useFullList(key("class-sessions"), (page) =>
  unwrap(api.GET("/class-sessions", { params: { query: query(page) } })),
);
const schedules = useFullList(key("class-schedules"), (page) =>
  unwrap(api.GET("/class-schedules", { params: { query: query(page) } })),
);
const assignments = useFullList(key("teaching-assignments"), (page) =>
  unwrap(api.GET("/teaching-assignments", { params: { query: query(page) } })),
);

const items = computed(() =>
  [...sessions.items.value].sort(
    (a, b) => a.session_date.localeCompare(b.session_date) || a.start_period_no - b.start_period_no,
  ),
);

const headers = [
  { title: "Ngày", key: "session_date" },
  { title: "Tiết", key: "periods" },
  { title: "Phòng", key: "room_id" },
  { title: "Giảng viên", key: "lecturer_id" },
  { title: "Nội dung", key: "topic" },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields = computed<FormField[]>(() => [
  {
    key: "class_schedule_id",
    label: "Theo lịch học",
    type: "select",
    wide: true,
    items: schedules.items.value.map((item) => ({
      title: `${DAYS_OF_WEEK[item.day_of_week]}, ${formatPeriods(item.start_period_no, item.end_period_no)} · ${rooms.label(item.room_id)}`,
      value: item.id,
    })),
  },
  {
    key: "lecturer_id",
    label: "Giảng viên",
    type: "select",
    items: assignments.items.value.map((item) => ({
      title: lecturers.label(item.lecturer_id),
      value: item.lecturer_id,
    })),
  },
  { key: "session_date", label: "Ngày học", type: "date" },
  { key: "start_period_no", label: "Từ tiết", type: "select", items: periods.options.value },
  { key: "end_period_no", label: "Đến tiết", type: "select", items: periods.options.value },
  { key: "room_id", label: "Phòng", type: "select", searchable: true, items: rooms.options.value },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(SESSION_STATUS),
    default: "SCHEDULED",
  },
  { key: "topic", label: "Nội dung buổi học", maxLength: 255, wide: true },
]);

const crud = useCrud<ClassSession>(["class-sessions"], ["schedules"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/class-sessions/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateClassSessionBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật buổi học.";
  }
  await ensure(
    api.POST("/class-sessions", {
      body: {
        ...(values as Omit<Schemas["CreateClassSessionBody"], "course_class_id">),
        course_class_id: props.classId,
      },
    }),
    MESSAGES,
  );
  return "Đã thêm buổi học.";
}

function remove(item: ClassSession) {
  crud.remove({
    title: "Xoá buổi học",
    message: `Xoá buổi học ngày ${formatDate(item.session_date)}? Buổi đã điểm danh sẽ không xoá được.`,
    done: "Đã xoá buổi học.",
    action: () =>
      ensure(api.DELETE("/class-sessions/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <DataPanel :icon="NotebookTabs" :subtitle="`${items.length} buổi học`" title="Buổi học">
    <template v-if="canWrite" #actions>
      <AppButton
        :disabled="!schedules.items.value.length || !assignments.items.value.length"
        :prepend-icon="Plus"
        size="small"
        @click="crud.create()"
        tone="tonal"
      >
        Thêm buổi học
      </AppButton>
    </template>
    <p
      v-if="canWrite && (!schedules.items.value.length || !assignments.items.value.length)"
      class="border-line text-ink-mute border-b px-5 py-3 text-xs sm:px-7"
    >
      Cần có lịch học và giảng viên phụ trách trước khi thêm buổi học.
    </p>
    <AppTable
      :empty-icon="NotebookTabs"
      empty-title="Chưa có buổi học nào"
      :failure="sessions.failure.value"
      :headers="headers"
      :items="items"
      :loading="sessions.isLoading.value"
      @retry="sessions.refetch()"
    >
      <template #item.session_date="{ item }"
        ><span class="text-ink font-semibold whitespace-nowrap">{{
          formatDate(item.session_date)
        }}</span></template
      >
      <template #item.periods="{ item }">{{
        formatPeriods(item.start_period_no, item.end_period_no)
      }}</template>
      <template #item.room_id="{ item }">{{ rooms.label(item.room_id) }}</template>
      <template #item.lecturer_id="{ item }">{{ lecturers.label(item.lecturer_id) }}</template>
      <template #item.topic="{ item }"
        ><span class="line-clamp-2">{{ item.topic || "—" }}</span></template
      >
      <template #item.status="{ item }"
        ><StatusChip :status="SESSION_STATUS[item.status]"
      /></template>
      <template #item.actions="{ item }">
        <RowActions
          v-if="canWrite"
          :name="`buổi ${formatDate(item.session_date)}`"
          @edit="crud.edit(item)"
          @remove="remove(item)"
        />
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa buổi học"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm buổi học"
      :width="720"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
