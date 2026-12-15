<script setup lang="ts">
import { GraduationCap, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import type { components } from "#shared/types/api";
import { STUDENT_STATUS, type StudentProfile, type StudentStatus } from "#shared/types/people";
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
import { useCurriculums, useStudents, useUsers } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDate } from "@/utils/format";

definePage({ meta: { roles: ["ADMIN", "ACADEMIC_AFFAIRS"], title: "Sinh viên" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy tài khoản hoặc chương trình đào tạo.",
  409: "Tài khoản đã có hồ sơ, mã sinh viên bị trùng hoặc hồ sơ đang được sử dụng.",
  422: "Tài khoản phải có vai trò sinh viên và chương trình phải tồn tại.",
};

const { isAdmin } = useRole();
const curriculums = useCurriculums();
const users = useUsers(isAdmin);
const profiles = useStudents(isAdmin);
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const status = ref<StudentStatus | null>(null);
const list = usePagedList({
  key: ["students"],
  filters: () => ({ search: term.value?.trim() || undefined, status: status.value ?? undefined }),
  load: (query) => unwrap(api.GET("/students", { params: { query } })),
});

const headers = computed(() => [
  { title: "Mã sinh viên", key: "student_code" },
  ...(isAdmin.value ? [{ title: "Tài khoản", key: "user_id" }] : []),
  { title: "Chương trình", key: "curriculum_id" },
  { title: "Ngày nhập học", key: "enrollment_date" },
  { title: "Trạng thái", key: "student_status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
]);

const accountOptions = computed(() => {
  const taken = new Set(profiles.items.value.map((item) => item.user_id));
  return users.items.value
    .filter((user) => user.role === "STUDENT" && !taken.has(user.id))
    .map((user) => ({ title: `${user.full_name} · ${user.email}`, value: user.id }));
});

const fields = computed<FormField[]>(() => [
  {
    key: "user_id",
    label: "Tài khoản sinh viên",
    type: "select",
    searchable: true,
    items: accountOptions.value,
    onEdit: false,
    wide: true,
    hint: "Chỉ hiện tài khoản vai trò sinh viên chưa có hồ sơ.",
  },
  { key: "student_code", label: "Mã sinh viên", maxLength: 20 },
  { key: "enrollment_date", label: "Ngày nhập học", type: "date" },
  {
    key: "curriculum_id",
    label: "Chương trình đào tạo",
    type: "select",
    searchable: true,
    items: curriculums.options.value,
    wide: true,
  },
  {
    key: "student_status",
    label: "Trạng thái",
    type: "select",
    items: choices(STUDENT_STATUS),
    default: "ACTIVE",
  },
]);

const crud = useCrud<StudentProfile>(["students"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/students/{user_id}", {
        params: { path: { user_id: crud.editing.value.user_id } },
        body: changes as Schemas["UpdateStudentProfileBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật hồ sơ sinh viên.";
  }
  await ensure(
    api.POST("/students", { body: values as Schemas["CreateStudentProfileBody"] }),
    MESSAGES,
  );
  return "Đã tạo hồ sơ sinh viên.";
}

function remove(item: StudentProfile) {
  crud.remove({
    title: "Xoá hồ sơ sinh viên",
    message: `Xoá hồ sơ ${item.student_code}? Tài khoản đăng nhập vẫn được giữ; hồ sơ đã có đăng ký học sẽ không xoá được.`,
    done: "Đã xoá hồ sơ sinh viên.",
    action: () =>
      ensure(
        api.DELETE("/students/{user_id}", { params: { path: { user_id: item.user_id } } }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Hồ sơ học tập gắn với tài khoản sinh viên: mã sinh viên, chương trình và tình trạng học."
      eyebrow="Hồ sơ"
      title="Sinh viên"
    >
      <template v-if="isAdmin" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm hồ sơ
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="GraduationCap"
      :subtitle="`${list.total.value} hồ sơ`"
      title="Hồ sơ sinh viên"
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
          label="Tìm sinh viên"
          maxlength="254"
          :placeholder="isAdmin ? 'Mã sinh viên, họ tên hoặc email' : 'Mã sinh viên'"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(STUDENT_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="GraduationCap"
        :empty-title="term?.trim() || status ? 'Không có hồ sơ phù hợp' : 'Chưa có hồ sơ sinh viên'"
        :failure="list.failure.value"
        :headers="headers"
        item-value="user_id"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.student_code="{ item }"
          ><span class="text-ink font-bold">{{ item.student_code }}</span></template
        >
        <template #item.user_id="{ item }">
          <span class="text-ink-soft">{{ users.label(item.user_id) }}</span>
        </template>
        <template #item.curriculum_id="{ item }">{{
          curriculums.label(item.curriculum_id)
        }}</template>
        <template #item.enrollment_date="{ item }">{{ formatDate(item.enrollment_date) }}</template>
        <template #item.student_status="{ item }"
          ><StatusChip :status="STUDENT_STATUS[item.student_status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAdmin"
            :name="`hồ sơ ${item.student_code}`"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa hồ sơ sinh viên"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm hồ sơ sinh viên"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
