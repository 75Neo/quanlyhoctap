<script setup lang="ts">
import { Plus, Presentation } from "@lucide/vue";
import { computed } from "vue";

import type { TeachingAssignment } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import { useLecturers } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useFullList } from "@/composables/useFullList";
import { api } from "@/utils/api";
import { ensure, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import type { FormField, FormValues } from "@/utils/form";
import { formatDateTime } from "@/utils/format";

const MESSAGES = {
  404: "Không tìm thấy lớp hoặc hồ sơ giảng viên.",
  409: "Giảng viên đã được phân công cho lớp này.",
  422: "Giảng viên phải đang công tác và lớp chưa bị huỷ.",
};

const props = defineProps<{ classId: string; canWrite: boolean }>();

const lecturers = useLecturers();
const list = useFullList(
  () => ["teaching-assignments", props.classId],
  (page) =>
    unwrap(
      api.GET("/teaching-assignments", {
        params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: props.classId } },
      }),
    ),
);

const headers = [
  { title: "Giảng viên", key: "lecturer_id" },
  { title: "Phân công lúc", key: "assigned_at" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const crud = useCrud<TeachingAssignment>(["teaching-assignments"]);
const fields = computed<FormField[]>(() => {
  const taken = new Set(list.items.value.map((item) => item.lecturer_id));
  return [
    {
      key: "lecturer_id",
      label: "Giảng viên",
      type: "select",
      searchable: true,
      wide: true,
      items: lecturers.items.value
        .filter((item) => item.lecturer_status === "ACTIVE" && !taken.has(item.user_id))
        .map((item) => ({ title: lecturers.label(item.user_id), value: item.user_id })),
    },
  ];
});

async function save(values: FormValues) {
  await ensure(
    api.POST("/teaching-assignments", {
      body: { course_class_id: props.classId, lecturer_id: String(values.lecturer_id) },
    }),
    MESSAGES,
  );
  return "Đã phân công giảng viên.";
}

function remove(item: TeachingAssignment) {
  crud.remove({
    title: "Huỷ phân công",
    message: `Huỷ phân công ${lecturers.label(item.lecturer_id)} khỏi lớp này?`,
    confirmLabel: "Huỷ phân công",
    done: "Đã huỷ phân công giảng viên.",
    action: () =>
      ensure(
        api.DELETE("/teaching-assignments/{course_class_id}/{lecturer_id}", {
          params: {
            path: { course_class_id: item.course_class_id, lecturer_id: item.lecturer_id },
          },
        }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <DataPanel
    :icon="Presentation"
    :subtitle="`${list.items.value.length} giảng viên`"
    title="Giảng viên phụ trách"
  >
    <template v-if="canWrite" #actions>
      <AppButton :prepend-icon="Plus" size="small" @click="crud.create()" tone="tonal"
        >Phân công</AppButton
      >
    </template>
    <AppTable
      :empty-icon="Presentation"
      empty-title="Lớp chưa có giảng viên"
      :failure="list.failure.value"
      :headers="headers"
      item-value="lecturer_id"
      :items="list.items.value"
      :loading="list.isLoading.value"
      @retry="list.refetch()"
    >
      <template #item.lecturer_id="{ item }">
        <span class="text-ink font-semibold">{{ lecturers.label(item.lecturer_id) }}</span>
      </template>
      <template #item.assigned_at="{ item }">{{ formatDateTime(item.assigned_at) }}</template>
      <template #item.actions="{ item }">
        <RowActions
          v-if="canWrite"
          :edit="false"
          :name="lecturers.label(item.lecturer_id)"
          remove-label="Huỷ phân công"
          @remove="remove(item)"
        />
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      :fields="fields"
      :save="save"
      title="Phân công giảng viên"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
