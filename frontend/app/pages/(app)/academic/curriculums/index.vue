<script setup lang="ts">
import { ArrowUpRight, Plus, RefreshCw, Route, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { ref } from "vue";

import { CURRICULUM_STATUS, type Curriculum, type CurriculumStatus } from "#shared/types/academic";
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

definePage({
  meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN", "LECTURER"], title: "Chương trình đào tạo" },
});

type Schemas = components["schemas"];

const CURRICULUM_MESSAGES = {
  404: "Không tìm thấy chương trình đào tạo.",
  409: "Mã chương trình đã tồn tại hoặc chương trình đang có sinh viên theo học.",
};

const { isAffairs } = useRole();
const status = ref<CurriculumStatus | null>(null);
const search = ref<string | null>(null);
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["curriculums"],
  filters: () => ({
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/curriculums", { params: { query } })),
});

const headers = [
  { title: "Chương trình", key: "name" },
  { title: "Phiên bản", key: "version_no", align: "end" as const },
  { title: "Tổng tín chỉ", key: "total_credits", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  { key: "code", label: "Mã chương trình", maxLength: 30 },
  { key: "name", label: "Tên chương trình", maxLength: 200, wide: true },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(CURRICULUM_STATUS),
    onCreate: false,
  },
];

const crud = useCrud<Curriculum>(["curriculums"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/curriculums/{curriculum_id}", {
        params: { path: { curriculum_id: crud.editing.value.id } },
        body: changes as Schemas["UpdateCurriculumBody"],
      }),
      CURRICULUM_MESSAGES,
    );
    return "Đã cập nhật chương trình.";
  }
  await ensure(
    api.POST("/curriculums", { body: values as Schemas["CreateCurriculumBody"] }),
    CURRICULUM_MESSAGES,
  );
  return "Đã tạo chương trình đào tạo.";
}

function remove(item: Curriculum) {
  crud.remove({
    title: "Xoá chương trình đào tạo",
    message: `Xoá chương trình ${item.code}? Chương trình đang có sinh viên theo học sẽ không xoá được.`,
    done: "Đã xoá chương trình đào tạo.",
    action: () =>
      ensure(
        api.DELETE("/curriculums/{curriculum_id}", {
          params: { path: { curriculum_id: item.id } },
        }),
        CURRICULUM_MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Khung chương trình gồm các học phần bắt buộc và tự chọn theo học kỳ đề xuất."
      eyebrow="Danh mục đào tạo"
      title="Chương trình đào tạo"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm chương trình
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="Route"
      :subtitle="`${list.total.value} chương trình`"
      title="Danh sách chương trình"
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
          label="Tìm mã hoặc tên chương trình"
          maxlength="200"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(CURRICULUM_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="Route"
        empty-title="Không tìm thấy chương trình đào tạo"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.name="{ item }">
          <RouterLink
            class="text-ink block py-3 no-underline hover:underline"
            :to="`/academic/curriculums/${item.id}`"
          >
            <p class="text-ink font-bold">{{ item.name }}</p>
            <p class="text-ink-mute text-xs">{{ item.code }}</p>
          </RouterLink>
        </template>
        <template #item.status="{ item }"
          ><StatusChip :status="CURRICULUM_STATUS[item.status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            :edit="isAffairs"
            :name="`chương trình ${item.code}`"
            :remove="isAffairs"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          >
            <AppButton
              :aria-label="`Xem học phần của chương trình ${item.code}`"
              :icon="ArrowUpRight"
              size="small"
              :to="`/academic/curriculums/${item.id}`"
              tone="text"
            />
          </RowActions>
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa chương trình"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm chương trình đào tạo"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
