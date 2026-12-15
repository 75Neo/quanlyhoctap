<script setup lang="ts">
import { BookOpen, ListTree, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { ref } from "vue";

import { COURSE_STATUS, type Course, type CourseStatus } from "#shared/types/academic";
import type { components } from "#shared/types/api";
import PrerequisitesDialog from "@/components/academic/PrerequisitesDialog.vue";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Học phần" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy học phần.",
  409: "Mã học phần đã tồn tại hoặc học phần đang được sử dụng.",
};

const { isAffairs } = useRole();
const status = ref<CourseStatus | null>(null);
const search = ref<string | null>(null);
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["courses"],
  filters: () => ({
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/courses", { params: { query } })),
});

const headers = [
  { title: "Học phần", key: "name" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  { key: "code", label: "Mã học phần", maxLength: 20 },
  { key: "credits", label: "Số tín chỉ", type: "number", min: 1, max: 20 },
  { key: "name", label: "Tên học phần", maxLength: 200, wide: true },
  {
    key: "description",
    label: "Mô tả",
    type: "textarea",
    optional: true,
    blank: "",
    maxLength: 2000,
  },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(COURSE_STATUS),
    onCreate: false,
  },
];

const crud = useCrud<Course>(["courses"]);
const prerequisitesOpen = ref(false);
const selected = ref<Course | null>(null);

function showPrerequisites(item: Course) {
  selected.value = item;
  prerequisitesOpen.value = true;
}

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/courses/{course_id}", {
        params: { path: { course_id: crud.editing.value.id } },
        body: changes as Schemas["UpdateCourseBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật học phần.";
  }
  await ensure(api.POST("/courses", { body: values as Schemas["CreateCourseBody"] }), MESSAGES);
  return "Đã tạo học phần.";
}

function remove(item: Course) {
  crud.remove({
    title: "Xoá học phần",
    message: `Xoá học phần ${item.code}? Học phần đã có lớp, nằm trong chương trình hoặc là điều kiện tiên quyết sẽ không xoá được.`,
    done: "Đã xoá học phần.",
    action: () =>
      ensure(
        api.DELETE("/courses/{course_id}", { params: { path: { course_id: item.id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Học phần, số tín chỉ và điều kiện tiên quyết."
      eyebrow="Danh mục đào tạo"
      title="Học phần"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm học phần
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="BookOpen"
      :subtitle="`${list.total.value} học phần`"
      title="Danh sách học phần"
    >
      <template #actions>
        <AppButton
          :loading="list.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="list.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7">
        <AppTextField
          v-model="search"
          clearable
          hide-details
          label="Tìm mã hoặc tên học phần"
          maxlength="200"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(COURSE_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="BookOpen"
        empty-title="Không tìm thấy học phần"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.name="{ item }">
          <div class="max-w-xl py-3">
            <p class="text-ink font-bold">{{ item.code }} · {{ item.name }}</p>
            <p v-if="item.description" class="text-ink-mute line-clamp-2 text-xs">
              {{ item.description }}
            </p>
          </div>
        </template>
        <template #item.status="{ item }"
          ><StatusChip :status="COURSE_STATUS[item.status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            :edit="isAffairs"
            :name="`học phần ${item.code}`"
            :remove="isAffairs"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          >
            <AppButton
              :aria-label="`Học phần tiên quyết của ${item.code}`"
              :icon="ListTree"
              size="small"
              @click="showPrerequisites(item)"
              tone="text"
            />
          </RowActions>
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa học phần"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm học phần"
      @saved="crud.refresh"
    />
    <PrerequisitesDialog v-model="prerequisitesOpen" :can-write="isAffairs" :course="selected" />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
