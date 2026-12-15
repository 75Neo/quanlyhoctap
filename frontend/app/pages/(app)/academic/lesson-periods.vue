<script setup lang="ts">
import { Clock, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import type { components } from "#shared/types/api";
import type { LessonPeriod } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import type { FormField, FormValues } from "@/utils/form";
import { formatTime } from "@/utils/format";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Tiết học" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy tiết học.",
  409: "Số tiết đã tồn tại hoặc tiết đang được dùng trong lịch.",
  422: "Giờ kết thúc phải sau giờ bắt đầu.",
};

const { isAffairs } = useRole();
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const keyword = computed(() => term.value?.trim() || undefined);
const list = usePagedList({
  key: ["lesson-periods"],
  limit: 50,
  filters: () => ({ search: keyword.value }),
  load: async (query) => {
    const result = await unwrap(api.GET("/lesson-periods", { params: { query } }));
    return { ...result, items: [...result.items].sort((a, b) => a.period_no - b.period_no) };
  },
});

const headers = [
  { title: "Tiết", key: "period_no" },
  { title: "Tên", key: "name" },
  { title: "Bắt đầu", key: "start_time" },
  { title: "Kết thúc", key: "end_time" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  { key: "period_no", label: "Số tiết", type: "number", min: 1, max: 30, onEdit: false },
  { key: "name", label: "Tên tiết", maxLength: 30, hint: "Ví dụ: Tiết 1" },
  { key: "start_time", label: "Giờ bắt đầu", type: "time" },
  { key: "end_time", label: "Giờ kết thúc", type: "time" },
];

const crud = useCrud<LessonPeriod>(["lesson-periods"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/lesson-periods/{period_no}", {
        params: { path: { period_no: crud.editing.value.period_no } },
        body: changes as Schemas["UpdateLessonPeriodBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật tiết học.";
  }
  await ensure(
    api.POST("/lesson-periods", { body: values as Schemas["CreateLessonPeriodBody"] }),
    MESSAGES,
  );
  return "Đã thêm tiết học.";
}

function remove(item: LessonPeriod) {
  crud.remove({
    title: "Xoá tiết học",
    message: `Xoá tiết ${item.period_no}? Tiết đang được dùng trong lịch học hoặc lịch thi sẽ không xoá được.`,
    done: "Đã xoá tiết học.",
    action: () =>
      ensure(
        api.DELETE("/lesson-periods/{period_no}", {
          params: { path: { period_no: item.period_no } },
        }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Khung giờ của từng tiết trong ngày, dùng để xếp lịch học và lịch thi."
      eyebrow="Tổ chức giảng dạy"
      title="Tiết học"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm tiết học
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel :icon="Clock" :subtitle="`${list.total.value} tiết học`" title="Khung giờ tiết học">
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
          label="Tìm tên tiết hoặc giờ"
          :maxlength="100"
          :prepend-inner-icon="Search"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="Clock"
        :empty-title="keyword ? 'Không có tiết học phù hợp' : 'Chưa có tiết học nào'"
        :failure="list.failure.value"
        :headers="headers"
        item-value="period_no"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.period_no="{ item }"
          ><span class="text-ink font-bold">{{ item.period_no }}</span></template
        >
        <template #item.start_time="{ item }">{{ formatTime(item.start_time) }}</template>
        <template #item.end_time="{ item }">{{ formatTime(item.end_time) }}</template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAffairs"
            :name="`tiết ${item.period_no}`"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa tiết học"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm tiết học"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
