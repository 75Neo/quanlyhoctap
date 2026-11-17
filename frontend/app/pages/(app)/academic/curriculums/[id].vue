<script setup lang="ts">
import { BookOpen, Plus, RefreshCw, Route } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";
import { useRoute } from "vue-router";

import { CURRICULUM_STATUS, type CurriculumCourse } from "#shared/types/academic";
import type { components } from "#shared/types/api";
import DataPanel from "@/components/DataPanel.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { describeFailure, ensure, unwrap } from "@/utils/api-errors";
import type { FormField, FormValues } from "@/utils/form";

definePage({
  meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN", "LECTURER"], title: "Chi tiết chương trình" },
});

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy chương trình hoặc học phần.",
  409: "Học phần đã có trong chương trình.",
};

const route = useRoute("/(app)/academic/curriculums/[id]");
const id = computed(() => route.params.id);
const { isAffairs } = useRole();
const courses = useCourses();

const curriculum = useQuery({
  key: () => ["curriculums", id.value],
  query: () =>
    unwrap(
      api.GET("/curriculums/{curriculum_id}", { params: { path: { curriculum_id: id.value } } }),
      MESSAGES,
    ),
});
const entries = useQuery({
  key: () => ["curriculums", id.value, "courses"],
  query: () =>
    unwrap(
      api.GET("/curriculums/{curriculum_id}/courses", {
        params: { path: { curriculum_id: id.value } },
      }),
      MESSAGES,
    ),
});

const items = computed(() =>
  [...(entries.data.value ?? [])].sort((a, b) => a.recommended_semester - b.recommended_semester),
);
const credits = computed(() =>
  items.value.reduce(
    (sum, item) => sum + (courses.byId.value.get(item.course_id)?.credits ?? 0),
    0,
  ),
);
const failure = computed(() =>
  curriculum.error.value ? describeFailure(curriculum.error.value) : null,
);
const entriesFailure = computed(() =>
  entries.error.value ? describeFailure(entries.error.value) : null,
);

const headers = [
  { title: "Học phần", key: "course_id" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Học kỳ đề xuất", key: "recommended_semester", align: "end" as const },
  { title: "Loại", key: "is_required" },
  { title: "Nhóm", key: "course_group" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const crud = useCrud<CurriculumCourse>(["curriculums"]);
const available = computed(() => {
  const taken = new Set(items.value.map((item) => item.course_id));
  return courses.options.value.filter((option) => !taken.has(option.value));
});
const fields = computed<FormField[]>(() => [
  {
    key: "course_id",
    label: "Học phần",
    type: "select",
    searchable: true,
    items: available.value,
    onEdit: false,
    wide: true,
  },
  { key: "recommended_semester", label: "Học kỳ đề xuất", type: "number", min: 1, max: 20 },
  { key: "course_group", label: "Nhóm học phần", optional: true, blank: "", maxLength: 50 },
  { key: "is_required", label: "Học phần bắt buộc", type: "switch", default: true, wide: true },
]);

async function save(values: FormValues) {
  const editing = crud.editing.value;
  if (editing) {
    await ensure(
      api.PUT("/curriculums/{curriculum_id}/courses/{course_id}", {
        params: { path: { curriculum_id: id.value, course_id: editing.course_id } },
        body: values as Schemas["UpdateCurriculumCourseBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật học phần trong chương trình.";
  }
  await ensure(
    api.POST("/curriculums/{curriculum_id}/courses", {
      params: { path: { curriculum_id: id.value } },
      body: values as Schemas["AddCurriculumCourseBody"],
    }),
    MESSAGES,
  );
  return "Đã thêm học phần vào chương trình.";
}

function remove(item: CurriculumCourse) {
  crud.remove({
    title: "Loại học phần khỏi chương trình",
    message: `Loại ${courses.label(item.course_id)} khỏi chương trình?`,
    confirmLabel: "Loại bỏ",
    done: "Đã loại học phần khỏi chương trình.",
    action: () =>
      ensure(
        api.DELETE("/curriculums/{curriculum_id}/courses/{course_id}", {
          params: { path: { curriculum_id: id.value, course_id: item.course_id } },
        }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <ErrorState v-if="failure" :title="failure" @retry="curriculum.refetch()" />
    <template v-else>
      <PageHeader
        :description="
          curriculum.data.value
            ? `Mã ${curriculum.data.value.code} · phiên bản ${curriculum.data.value.version_no} · ${curriculum.data.value.total_credits} tín chỉ`
            : 'Đang tải chương trình…'
        "
        eyebrow="Chương trình đào tạo"
        :title="curriculum.data.value?.name ?? 'Chương trình đào tạo'"
      >
        <template #actions>
          <StatusChip
            v-if="curriculum.data.value"
            :status="CURRICULUM_STATUS[curriculum.data.value.status]"
          />
          <AppButton
            v-if="isAffairs"
            :prepend-icon="Plus"
            size="large"
            @click="crud.create()"
            tone="primary"
          >
            Thêm học phần
          </AppButton>
        </template>
      </PageHeader>

      <DataPanel
        :icon="Route"
        :subtitle="`${items.length} học phần · ${credits} tín chỉ`"
        title="Học phần trong chương trình"
      >
        <template #actions>
          <AppButton
            :loading="entries.isLoading.value"
            :prepend-icon="RefreshCw"
            size="small"
            @click="entries.refetch()"
            tone="text"
          >
            Làm mới
          </AppButton>
        </template>
        <AppTable
          :empty-icon="BookOpen"
          empty-title="Chương trình chưa có học phần"
          :failure="entriesFailure"
          :headers="headers"
          item-value="course_id"
          :items="items"
          :loading="entries.isLoading.value"
          @retry="entries.refetch()"
        >
          <template #item.course_id="{ item }">
            <span class="text-ink font-semibold">{{ courses.label(item.course_id) }}</span>
          </template>
          <template #item.credits="{ item }">{{
            courses.byId.value.get(item.course_id)?.credits ?? "—"
          }}</template>
          <template #item.is_required="{ item }">
            <StatusChip
              :status="
                item.is_required
                  ? { label: 'Bắt buộc', tone: 'info' }
                  : { label: 'Tự chọn', tone: 'neutral' }
              "
            />
          </template>
          <template #item.course_group="{ item }">{{ item.course_group || "—" }}</template>
          <template #item.actions="{ item }">
            <RowActions
              v-if="isAffairs"
              :name="courses.label(item.course_id)"
              remove-label="Loại"
              @edit="crud.edit(item)"
              @remove="remove(item)"
            />
          </template>
        </AppTable>
      </DataPanel>
    </template>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa học phần trong chương trình"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm học phần vào chương trình"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
