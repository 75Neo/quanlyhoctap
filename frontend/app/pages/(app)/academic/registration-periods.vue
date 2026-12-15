<script setup lang="ts">
import { CalendarClock, LockKeyhole, Plus, RefreshCw, Search, Unlock } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import type { components } from "#shared/types/api";
import {
  REGISTRATION_PERIOD_STATUS,
  type RegistrationPeriod,
  type RegistrationPeriodStatus,
} from "#shared/types/enrollment";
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
import { useSemesters } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDateTime } from "@/utils/format";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Đợt đăng ký" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy đợt đăng ký hoặc học kỳ.",
  409: "Học kỳ đã có đợt đăng ký đang mở, đợt đã có lượt đăng ký hoặc trạng thái không cho phép thao tác này.",
  422: "Thời gian không hợp lệ: bắt đầu < kết thúc và hạn huỷ không sau thời điểm kết thúc.",
};

const { isAffairs } = useRole();
const semesters = useSemesters();
const semesterId = ref<string | null>(null);
const status = ref<RegistrationPeriodStatus | null>(null);
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["registration-periods"],
  filters: () => ({
    semester_id: semesterId.value ?? undefined,
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/registration-periods", { params: { query } })),
});

const headers = [
  { title: "Đợt đăng ký", key: "name" },
  { title: "Thời gian", key: "window" },
  { title: "Hạn huỷ", key: "cancel_until" },
  { title: "Tối đa", key: "max_credits", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields = computed<FormField[]>(() => [
  {
    key: "semester_id",
    label: "Học kỳ",
    type: "select",
    items: semesters.options.value,
    wide: true,
  },
  {
    key: "name",
    label: "Tên đợt",
    maxLength: 100,
    wide: true,
    hint: "Ví dụ: Đăng ký chính thức HK1",
  },
  { key: "start_at", label: "Mở lúc", type: "datetime" },
  { key: "end_at", label: "Đóng lúc", type: "datetime" },
  { key: "cancel_until", label: "Hạn huỷ đăng ký", type: "datetime" },
  { key: "max_credits", label: "Số tín chỉ tối đa", type: "number", min: 1, max: 60 },
]);

const crud = useCrud<RegistrationPeriod>(["registration-periods"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/registration-periods/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateRegistrationPeriodBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật đợt đăng ký.";
  }
  await ensure(
    api.POST("/registration-periods", { body: values as Schemas["CreateRegistrationPeriodBody"] }),
    MESSAGES,
  );
  return "Đã tạo đợt đăng ký.";
}

function toggle(item: RegistrationPeriod) {
  const opening = item.status !== "OPEN";
  crud.confirm.ask({
    title: opening ? "Mở đợt đăng ký" : "Đóng đợt đăng ký",
    message: opening
      ? `Mở ${item.name}? Sinh viên có thể đăng ký lớp học phần của ${semesters.label(item.semester_id)} ngay.`
      : `Đóng ${item.name}? Sinh viên sẽ không đăng ký thêm được; việc huỷ đăng ký vẫn theo hạn huỷ của đợt.`,
    confirmLabel: opening ? "Mở đợt" : "Đóng đợt",
    action: async () => {
      const path = { params: { path: { id: item.id } } };
      await ensure(
        opening
          ? api.POST("/registration-periods/{id}/open", path)
          : api.POST("/registration-periods/{id}/close", path),
        MESSAGES,
      );
      crud.refresh(opening ? "Đã mở đợt đăng ký." : "Đã đóng đợt đăng ký.");
    },
  });
}

function remove(item: RegistrationPeriod) {
  crud.remove({
    title: "Xoá đợt đăng ký",
    message: `Xoá ${item.name}? Đợt đã có sinh viên đăng ký sẽ không xoá được.`,
    done: "Đã xoá đợt đăng ký.",
    action: () =>
      ensure(
        api.DELETE("/registration-periods/{id}", { params: { path: { id: item.id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Khoảng thời gian sinh viên tự đăng ký và huỷ đăng ký lớp học phần trong một học kỳ."
      eyebrow="Đăng ký học phần"
      title="Đợt đăng ký"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary"
          >Tạo đợt đăng ký</AppButton
        >
      </template>
    </PageHeader>

    <DataPanel
      :icon="CalendarClock"
      :subtitle="`${list.total.value} đợt đăng ký`"
      title="Danh sách đợt đăng ký"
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
          clearable
          hide-details
          label="Tìm tên đợt đăng ký"
          :maxlength="100"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="semesterId"
          clearable
          hide-details
          :items="semesters.options.value"
          label="Học kỳ"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(REGISTRATION_PERIOD_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="CalendarClock"
        :empty-title="
          term?.trim() || semesterId || status
            ? 'Không có đợt đăng ký phù hợp'
            : 'Chưa có đợt đăng ký'
        "
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.name="{ item }">
          <p class="text-ink font-bold">{{ item.name }}</p>
          <p class="text-ink-mute text-xs">{{ semesters.label(item.semester_id) }}</p>
        </template>
        <template #item.window="{ item }">
          <span class="text-ink-soft"
            >{{ formatDateTime(item.start_at) }} – {{ formatDateTime(item.end_at) }}</span
          >
        </template>
        <template #item.cancel_until="{ item }">{{ formatDateTime(item.cancel_until) }}</template>
        <template #item.max_credits="{ item }">{{ item.max_credits }} TC</template>
        <template #item.status="{ item }"
          ><StatusChip :status="REGISTRATION_PERIOD_STATUS[item.status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAffairs"
            :name="item.name"
            :remove="item.status !== 'OPEN'"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          >
            <AppButton
              :aria-label="item.status === 'OPEN' ? `Đóng ${item.name}` : `Mở ${item.name}`"
              :icon="item.status === 'OPEN' ? LockKeyhole : Unlock"
              size="small"
              @click="toggle(item)"
              tone="text"
            />
          </RowActions>
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa đợt đăng ký"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Tạo đợt đăng ký"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
