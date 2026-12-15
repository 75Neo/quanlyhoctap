<script setup lang="ts">
import { CalendarDays, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import { SEMESTER_STATUS, type Semester, type SemesterStatus } from "#shared/types/academic";
import type { components } from "#shared/types/api";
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
import { useAcademicYears } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDate } from "@/utils/format";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Học kỳ" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy học kỳ.",
  409: "Học kỳ đã tồn tại trong năm học hoặc đang được sử dụng.",
  422: "Thông tin học kỳ không hợp lệ (thời gian phải nằm trong năm học).",
};

const { isAffairs } = useRole();
const years = useAcademicYears();
const yearId = ref<string | null>(null);
const status = ref<SemesterStatus | null>(null);
const search = ref<string | null>(null);
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["semesters"],
  filters: () => ({
    academic_year_id: yearId.value ?? undefined,
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/semesters", { params: { query } })),
});

const headers = [
  { title: "Học kỳ", key: "name" },
  { title: "Năm học", key: "academic_year_id" },
  { title: "Thời gian", key: "dates" },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields = computed<FormField[]>(() => [
  {
    key: "academic_year_id",
    label: "Năm học",
    type: "select",
    items: years.options.value,
    onEdit: false,
    wide: true,
  },
  { key: "semester_no", label: "Học kỳ số", type: "number", min: 1, max: 4 },
  { key: "name", label: "Tên học kỳ", maxLength: 50, hint: "Ví dụ: Học kỳ 1 2026-2027" },
  { key: "start_date", label: "Ngày bắt đầu", type: "date" },
  { key: "end_date", label: "Ngày kết thúc", type: "date" },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(SEMESTER_STATUS),
    onCreate: false,
  },
]);

const crud = useCrud<Semester>(["semesters"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/semesters/{semester_id}", {
        params: { path: { semester_id: crud.editing.value.id } },
        body: changes as Schemas["UpdateSemesterBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật học kỳ.";
  }
  await ensure(api.POST("/semesters", { body: values as Schemas["CreateSemesterBody"] }), MESSAGES);
  return "Đã tạo học kỳ.";
}

function remove(item: Semester) {
  crud.remove({
    title: "Xoá học kỳ",
    message: `Xoá ${item.name}? Không thể xoá học kỳ đã có lớp học phần hoặc đợt đăng ký.`,
    done: "Đã xoá học kỳ.",
    action: () =>
      ensure(
        api.DELETE("/semesters/{semester_id}", { params: { path: { semester_id: item.id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Các học kỳ trong từng năm học; lớp học phần và đợt đăng ký gắn với học kỳ."
      eyebrow="Danh mục đào tạo"
      title="Học kỳ"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm học kỳ
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="CalendarDays"
      :subtitle="`${list.total.value} học kỳ`"
      title="Danh sách học kỳ"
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
      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7 lg:grid-cols-3">
        <AppTextField
          v-model="search"
          class="sm:col-span-2 lg:col-span-1"
          clearable
          hide-details
          label="Tìm tên học kỳ"
          maxlength="200"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="yearId"
          clearable
          hide-details
          :items="years.options.value"
          label="Năm học"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(SEMESTER_STATUS)"
          label="Trạng thái"
        />
      </div>

      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="CalendarDays"
        empty-title="Không tìm thấy học kỳ"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.name="{ item }">
          <p class="text-ink font-bold">{{ item.name }}</p>
          <p class="text-ink-mute text-xs">Học kỳ số {{ item.semester_no }}</p>
        </template>
        <template #item.academic_year_id="{ item }">{{
          years.label(item.academic_year_id)
        }}</template>
        <template #item.dates="{ item }">
          <span class="text-ink-soft whitespace-nowrap">
            {{ formatDate(item.start_date) }} – {{ formatDate(item.end_date) }}
          </span>
        </template>
        <template #item.status="{ item }"
          ><StatusChip :status="SEMESTER_STATUS[item.status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAffairs"
            :name="item.name"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa học kỳ"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm học kỳ"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
