<script setup lang="ts">
import { ArrowLeftRight, ClipboardList, Plus, RefreshCw, Search, UserX } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import {
  COURSE_RESULT,
  ENROLLMENT_STATUS,
  type Enrollment,
  type EnrollmentStatus,
} from "#shared/types/enrollment";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import {
  useCourseClasses,
  useCourses,
  useRegistrationPeriods,
  useStudents,
} from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDateTime, formatNumber } from "@/utils/format";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Ghi danh" } });

const MESSAGES = {
  404: "Không tìm thấy sinh viên, lớp hoặc đợt đăng ký.",
  409: "Sinh viên đã đăng ký lớp, lớp đã đủ chỗ, vượt tín chỉ tối đa hoặc đăng ký đã kết thúc.",
  422: "Đợt đăng ký phải thuộc học kỳ của lớp và sinh viên phải đủ điều kiện tiên quyết.",
};

const { isAffairs } = useRole();
const students = useStudents();
const classes = useCourseClasses();
const courses = useCourses();
const periods = useRegistrationPeriods();
const classId = ref<string | null>(null);
const status = ref<EnrollmentStatus | null>(null);
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["enrollments"],
  filters: () => ({
    course_class_id: classId.value ?? undefined,
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/enrollments", { params: { query } })),
});

const headers = [
  { title: "Sinh viên", key: "student_id" },
  { title: "Lớp học phần", key: "course_class_id" },
  { title: "Đợt đăng ký", key: "registration_period_id" },
  { title: "Đăng ký lúc", key: "registered_at" },
  { title: "Trạng thái", key: "status" },
  { title: "Kết quả", key: "result" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const classOptions = computed(() =>
  classes.items.value.map((item) => ({
    title: `${item.class_code} · ${courses.byId.value.get(item.course_id)?.name ?? ""}`,
    value: item.id,
  })),
);

const mode = ref<"create" | "move">("create");
const crud = useCrud<Enrollment>(["enrollments"], ["roster"]);
const fields = computed<FormField[]>(() => {
  const target = crud.editing.value;
  const semester = target ? classes.byId.value.get(target.course_class_id)?.semester_id : undefined;
  const period: FormField = {
    key: "registration_period_id",
    label: "Đợt đăng ký",
    type: "select",
    wide: true,
    items: periods.items.value
      .filter((item) => !semester || item.semester_id === semester)
      .map((item) => ({ title: item.name, value: item.id })),
  };
  if (mode.value === "move") return [period];
  return [
    {
      key: "student_id",
      label: "Sinh viên",
      type: "select",
      searchable: true,
      wide: true,
      items: students.items.value
        .filter((item) => item.student_status === "ACTIVE")
        .map((item) => ({ title: item.student_code, value: item.user_id })),
    },
    {
      key: "course_class_id",
      label: "Lớp học phần",
      type: "select",
      searchable: true,
      wide: true,
      items: classOptions.value,
    },
    period,
  ];
});

function create() {
  mode.value = "create";
  crud.create();
}

function move(item: Enrollment) {
  mode.value = "move";
  crud.edit(item);
}

async function save(values: FormValues, changes: FormValues) {
  const target = crud.editing.value;
  if (mode.value === "move" && target) {
    await ensure(
      api.PATCH("/enrollments/{id}", {
        params: { path: { id: target.id } },
        body: { registration_period_id: String(changes.registration_period_id) },
      }),
      MESSAGES,
    );
    return "Đã đổi đợt đăng ký.";
  }
  await ensure(
    api.POST("/enrollments", {
      body: {
        student_id: String(values.student_id),
        course_class_id: String(values.course_class_id),
        registration_period_id: String(values.registration_period_id),
      },
    }),
    MESSAGES,
  );
  return "Đã ghi danh sinh viên.";
}

function cancel(item: Enrollment) {
  crud.remove({
    title: "Huỷ ghi danh",
    message: `Huỷ ghi danh ${students.label(item.student_id)} khỏi lớp ${classes.label(item.course_class_id)}?`,
    confirmLabel: "Huỷ ghi danh",
    done: "Đã huỷ ghi danh.",
    action: () =>
      ensure(api.DELETE("/enrollments/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Toàn bộ lượt đăng ký lớp học phần; giáo vụ có thể ghi danh thay, đổi đợt hoặc huỷ."
      eyebrow="Đăng ký học phần"
      title="Ghi danh"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="create" tone="primary"
          >Ghi danh sinh viên</AppButton
        >
      </template>
    </PageHeader>

    <DataPanel
      :icon="ClipboardList"
      :subtitle="`${list.total.value} lượt đăng ký`"
      title="Danh sách ghi danh"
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
          label="Tìm mã sinh viên"
          :maxlength="100"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="classId"
          clearable
          hide-details
          :items="classOptions"
          label="Lớp học phần"
          searchable
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(ENROLLMENT_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="ClipboardList"
        :empty-title="
          term?.trim() || classId || status
            ? 'Không có lượt ghi danh phù hợp'
            : 'Chưa có lượt ghi danh'
        "
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.student_id="{ item }"
          ><span class="text-ink font-bold">{{ students.label(item.student_id) }}</span></template
        >
        <template #item.course_class_id="{ item }">
          <RouterLink
            class="text-brand font-semibold no-underline hover:underline"
            :to="`/academic/course-classes/${item.course_class_id}`"
          >
            {{ item.class_code ?? classes.label(item.course_class_id) }}
          </RouterLink>
        </template>
        <template #item.registration_period_id="{ item }">{{
          periods.label(item.registration_period_id)
        }}</template>
        <template #item.registered_at="{ item }"
          ><span class="whitespace-nowrap">{{ formatDateTime(item.registered_at) }}</span></template
        >
        <template #item.status="{ item }"
          ><StatusChip :status="ENROLLMENT_STATUS[item.status]"
        /></template>
        <template #item.result="{ item }">
          <span v-if="item.final_score !== null" class="whitespace-nowrap">
            {{ formatNumber(item.final_score) }} · {{ item.letter_grade }}
          </span>
          <StatusChip v-if="item.result" class="ml-2" :status="COURSE_RESULT[item.result]" />
          <span v-if="item.final_score === null && !item.result" class="text-ink-mute">—</span>
        </template>
        <template #item.actions="{ item }">
          <div v-if="isAffairs && item.status === 'REGISTERED'" class="flex justify-end gap-1">
            <AppButton
              :aria-label="`Đổi đợt đăng ký của ${students.label(item.student_id)}`"
              :icon="ArrowLeftRight"
              size="small"
              @click="move(item)"
              tone="text"
            />
            <AppButton
              :aria-label="`Huỷ ghi danh ${students.label(item.student_id)}`"
              :icon="UserX"
              size="small"
              @click="cancel(item)"
              tone="danger"
            />
          </div>
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Đổi đợt đăng ký"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Ghi danh sinh viên"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
