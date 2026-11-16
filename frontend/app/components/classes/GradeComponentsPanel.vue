<script setup lang="ts">
import { Percent, Plus } from "@lucide/vue";
import { computed } from "vue";

import type { components } from "#shared/types/api";
import {
  ATTENDANCE_COMPONENT,
  componentIssues,
  EXAM_COMPONENT,
  type GradeComponent,
} from "#shared/types/grading";
import { useGradeComponents } from "@/components/classes/useGradeComponents";
import DataPanel from "@/components/DataPanel.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import { useCrud } from "@/composables/useCrud";
import { api } from "@/utils/api";
import { ensure } from "@/utils/api-errors";
import type { FormField, FormValues } from "@/utils/form";
import { formatNumber } from "@/utils/format";

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy thành phần điểm.",
  409: "Thành phần đã có điểm, trùng thứ tự hoặc lớp đã chốt điểm.",
  422: "Tổng trọng số không được vượt quá 100%.",
};

const props = defineProps<{ classId: string; canWrite: boolean }>();

const list = useGradeComponents(() => props.classId);
const totalWeight = computed(() =>
  list.items.value.reduce((sum, item) => sum + Number(item.weight), 0),
);
const issues = computed(() => (list.items.value.length ? componentIssues(list.items.value) : []));

const headers = [
  { title: "Thứ tự", key: "display_order" },
  { title: "Thành phần", key: "name" },
  { title: "Trọng số", key: "weight", align: "end" as const },
  { title: "Thang điểm", key: "max_score", align: "end" as const },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  {
    key: "name",
    label: "Tên thành phần",
    maxLength: 100,
    wide: true,
    hint: `Bắt buộc có "${ATTENDANCE_COMPONENT}" và "${EXAM_COMPONENT}"; thêm các bài kiểm tra khác.`,
  },
  { key: "weight", label: "Trọng số (%)", type: "number", min: 0.01, max: 100, step: 0.01 },
  { key: "display_order", label: "Thứ tự hiển thị", type: "number", min: 1, max: 50 },
];

const crud = useCrud<GradeComponent>(["grade-components"], ["grades"]);
const initial = computed(() => ({ display_order: list.items.value.length + 1 }));

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/grade-components/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateGradeComponentBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật thành phần điểm.";
  }
  await ensure(
    api.POST("/grade-components", {
      body: {
        ...(values as Pick<
          Schemas["CreateGradeComponentBody"],
          "name" | "weight" | "display_order"
        >),
        course_class_id: props.classId,
        max_score: 10,
      },
    }),
    MESSAGES,
  );
  return "Đã thêm thành phần điểm.";
}

function remove(item: GradeComponent) {
  crud.remove({
    title: "Xoá thành phần điểm",
    message: `Xoá thành phần "${item.name}"? Thành phần đã có điểm sẽ không xoá được.`,
    done: "Đã xoá thành phần điểm.",
    action: () =>
      ensure(api.DELETE("/grade-components/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <DataPanel
    :icon="Percent"
    :subtitle="`Tổng trọng số ${formatNumber(totalWeight)}%`"
    title="Thành phần điểm"
  >
    <template v-if="canWrite" #actions>
      <AppButton :prepend-icon="Plus" size="small" @click="crud.create()" tone="tonal"
        >Thêm thành phần</AppButton
      >
    </template>
    <AppAlert v-if="issues.length" class="mx-5 mt-4 sm:mx-7" density="comfortable" type="warning">
      <p class="font-bold">Chưa đủ điều kiện chốt điểm:</p>
      <ul class="mt-1 list-disc pl-5">
        <li v-for="issue in issues" :key="issue">{{ issue }}</li>
      </ul>
    </AppAlert>
    <AppTable
      :empty-icon="Percent"
      empty-title="Chưa có thành phần điểm"
      :failure="list.failure.value"
      :headers="headers"
      :items="list.items.value"
      :loading="list.isLoading.value"
      @retry="list.refetch()"
    >
      <template #item.name="{ item }"
        ><span class="text-ink font-semibold">{{ item.name }}</span></template
      >
      <template #item.weight="{ item }">{{ formatNumber(item.weight) }}%</template>
      <template #item.max_score="{ item }">{{ formatNumber(item.max_score) }}</template>
      <template #item.actions="{ item }">
        <RowActions
          v-if="canWrite"
          :name="`thành phần ${item.name}`"
          @edit="crud.edit(item)"
          @remove="remove(item)"
        />
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa thành phần điểm"
      :fields="fields"
      :initial="initial"
      :item="crud.editing.value"
      :save="save"
      title="Thêm thành phần điểm"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
