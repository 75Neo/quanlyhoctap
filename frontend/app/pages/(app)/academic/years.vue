<script setup lang="ts">
import { CalendarRange, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { ref } from "vue";

import {
  ACADEMIC_YEAR_STATUS,
  type AcademicYear,
  type AcademicYearStatus,
} from "#shared/types/academic";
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
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDate } from "@/utils/format";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Năm học" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy năm học.",
  409: "Mã năm học đã tồn tại hoặc năm học đang có học kỳ.",
  422: "Thông tin năm học không hợp lệ (năm kết thúc phải sau năm bắt đầu).",
};

const { isAffairs } = useRole();
const status = ref<AcademicYearStatus | null>(null);
const search = ref<string | null>(null);
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["academic-years"],
  filters: () => ({
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/academic-years", { params: { query } })),
});

const headers = [
  { title: "Mã năm học", key: "code" },
  { title: "Niên khoá", key: "years" },
  { title: "Thời gian", key: "dates" },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  { key: "code", label: "Mã năm học", maxLength: 20, wide: true, hint: "Ví dụ: 2026-2027" },
  { key: "start_year", label: "Năm bắt đầu", type: "number", min: 2000, max: 2100 },
  { key: "end_year", label: "Năm kết thúc", type: "number", min: 2000, max: 2100 },
  { key: "start_date", label: "Ngày bắt đầu", type: "date" },
  { key: "end_date", label: "Ngày kết thúc", type: "date" },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(ACADEMIC_YEAR_STATUS),
    onCreate: false,
  },
];

const crud = useCrud<AcademicYear>(["academic-years"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/academic-years/{year_id}", {
        params: { path: { year_id: crud.editing.value.id } },
        body: changes as Schemas["UpdateAcademicYearBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật năm học.";
  }
  await ensure(
    api.POST("/academic-years", { body: values as Schemas["CreateAcademicYearBody"] }),
    MESSAGES,
  );
  return "Đã tạo năm học.";
}

function remove(item: AcademicYear) {
  crud.remove({
    title: "Xoá năm học",
    message: `Xoá năm học ${item.code}? Không thể xoá năm học đã có học kỳ.`,
    done: "Đã xoá năm học.",
    action: () =>
      ensure(
        api.DELETE("/academic-years/{year_id}", { params: { path: { year_id: item.id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Khung thời gian của từng năm học, làm cơ sở cho học kỳ và lớp học phần."
      eyebrow="Danh mục đào tạo"
      title="Năm học"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm năm học
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="CalendarRange"
      :subtitle="`${list.total.value} năm học`"
      title="Danh sách năm học"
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
          label="Tìm mã năm học"
          maxlength="200"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(ACADEMIC_YEAR_STATUS)"
          label="Trạng thái"
        />
      </div>

      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="CalendarRange"
        empty-title="Không tìm thấy năm học"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.code="{ item }">
          <span class="text-ink font-bold">{{ item.code }}</span>
        </template>
        <template #item.years="{ item }">{{ item.start_year }}–{{ item.end_year }}</template>
        <template #item.dates="{ item }">
          <span class="text-ink-soft whitespace-nowrap">
            {{ formatDate(item.start_date) }} – {{ formatDate(item.end_date) }}
          </span>
        </template>
        <template #item.status="{ item }">
          <StatusChip :status="ACADEMIC_YEAR_STATUS[item.status]" />
        </template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAffairs"
            :name="`năm học ${item.code}`"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa năm học"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm năm học"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
