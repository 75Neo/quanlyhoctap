<script setup lang="ts">
import { Plus, Presentation, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import type { components } from "#shared/types/api";
import { LECTURER_STATUS, type LecturerProfile, type LecturerStatus } from "#shared/types/people";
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
import { useLecturers, useUsers } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";

definePage({ meta: { roles: ["ADMIN", "ACADEMIC_AFFAIRS"], title: "Giảng viên" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy tài khoản.",
  409: "Tài khoản đã có hồ sơ, mã giảng viên bị trùng hoặc hồ sơ đang được phân công.",
  422: "Tài khoản phải có vai trò giảng viên.",
};

const { isAdmin } = useRole();
const users = useUsers(isAdmin);
const profiles = useLecturers(isAdmin);
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const status = ref<LecturerStatus | null>(null);
const list = usePagedList({
  key: ["lecturers"],
  filters: () => ({ search: term.value?.trim() || undefined, status: status.value ?? undefined }),
  load: (query) => unwrap(api.GET("/lecturers", { params: { query } })),
});

const headers = computed(() => [
  { title: "Mã giảng viên", key: "lecturer_code" },
  ...(isAdmin.value ? [{ title: "Tài khoản", key: "user_id" }] : []),
  { title: "Học hàm, học vị", key: "academic_title" },
  { title: "Trạng thái", key: "lecturer_status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
]);

const accountOptions = computed(() => {
  const taken = new Set(profiles.items.value.map((item) => item.user_id));
  return users.items.value
    .filter((user) => user.role === "LECTURER" && !taken.has(user.id))
    .map((user) => ({ title: `${user.full_name} · ${user.email}`, value: user.id }));
});

const fields = computed<FormField[]>(() => [
  {
    key: "user_id",
    label: "Tài khoản giảng viên",
    type: "select",
    searchable: true,
    items: accountOptions.value,
    onEdit: false,
    wide: true,
    hint: "Chỉ hiện tài khoản vai trò giảng viên chưa có hồ sơ.",
  },
  { key: "lecturer_code", label: "Mã giảng viên", maxLength: 20 },
  {
    key: "academic_title",
    label: "Học hàm, học vị",
    optional: true,
    blank: "",
    maxLength: 50,
    hint: "Ví dụ: TS., ThS.",
  },
  {
    key: "lecturer_status",
    label: "Trạng thái",
    type: "select",
    items: choices(LECTURER_STATUS),
    default: "ACTIVE",
  },
]);

const crud = useCrud<LecturerProfile>(["lecturers"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/lecturers/{user_id}", {
        params: { path: { user_id: crud.editing.value.user_id } },
        body: changes as Schemas["UpdateLecturerProfileBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật hồ sơ giảng viên.";
  }
  await ensure(
    api.POST("/lecturers", { body: values as Schemas["CreateLecturerProfileBody"] }),
    MESSAGES,
  );
  return "Đã tạo hồ sơ giảng viên.";
}

function remove(item: LecturerProfile) {
  crud.remove({
    title: "Xoá hồ sơ giảng viên",
    message: `Xoá hồ sơ ${item.lecturer_code}? Tài khoản đăng nhập vẫn được giữ; hồ sơ đang được phân công sẽ không xoá được.`,
    done: "Đã xoá hồ sơ giảng viên.",
    action: () =>
      ensure(
        api.DELETE("/lecturers/{user_id}", { params: { path: { user_id: item.user_id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Hồ sơ giảng dạy gắn với tài khoản giảng viên, dùng khi phân công lớp học phần."
      eyebrow="Hồ sơ"
      title="Giảng viên"
    >
      <template v-if="isAdmin" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm hồ sơ
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="Presentation"
      :subtitle="`${list.total.value} hồ sơ`"
      title="Hồ sơ giảng viên"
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
          label="Tìm giảng viên"
          maxlength="254"
          :placeholder="isAdmin ? 'Mã giảng viên, họ tên hoặc email' : 'Mã giảng viên'"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(LECTURER_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="Presentation"
        :empty-title="
          term?.trim() || status ? 'Không có hồ sơ phù hợp' : 'Chưa có hồ sơ giảng viên'
        "
        :failure="list.failure.value"
        :headers="headers"
        item-value="user_id"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.lecturer_code="{ item }"
          ><span class="text-ink font-bold">{{ item.lecturer_code }}</span></template
        >
        <template #item.user_id="{ item }"
          ><span class="text-ink-soft">{{ users.label(item.user_id) }}</span></template
        >
        <template #item.academic_title="{ item }">{{ item.academic_title || "—" }}</template>
        <template #item.lecturer_status="{ item }"
          ><StatusChip :status="LECTURER_STATUS[item.lecturer_status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAdmin"
            :name="`hồ sơ ${item.lecturer_code}`"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa hồ sơ giảng viên"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm hồ sơ giảng viên"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
