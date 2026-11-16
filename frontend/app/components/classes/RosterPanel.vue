<script setup lang="ts">
import { ArrowLeftRight, Download, UserPlus, UsersRound, UserX } from "@lucide/vue";
import { computed, ref } from "vue";

import { ENROLLMENT_STATUS, type EnrollmentStatus } from "#shared/types/enrollment";
import type { RosterStudent } from "#shared/types/scheduling";
import { ROSTER_MESSAGES, useRoster } from "@/components/classes/useRoster";
import DataPanel from "@/components/DataPanel.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTable from "@/components/ui/AppTable.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useAction } from "@/composables/useAction";
import { useRegistrationPeriods, useStudents } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useNoticeStore } from "@/stores/notice";
import { api } from "@/utils/api";
import { ensure } from "@/utils/api-errors";
import { downloadBlob } from "@/utils/download";
import type { FormField, FormValues } from "@/utils/form";

const MESSAGES = {
  404: "Không tìm thấy sinh viên, lớp hoặc đợt đăng ký.",
  409: "Sinh viên đã đăng ký lớp này, lớp đã đủ chỗ hoặc vượt số tín chỉ tối đa.",
  422: "Đợt đăng ký phải thuộc học kỳ của lớp và sinh viên phải đủ điều kiện tiên quyết.",
};

const props = defineProps<{
  classId: string;
  classCode: string;
  semesterId?: string;
  canEnroll?: boolean;
}>();

const notice = useNoticeStore();
const roster = useRoster(() => props.classId);
const students = useStudents(() => Boolean(props.canEnroll));
const periods = useRegistrationPeriods(() => Boolean(props.canEnroll));

const headers = computed(() => [
  { title: "STT", key: "index", sortable: false },
  { title: "Mã SV", key: "student_code" },
  { title: "Họ và tên", key: "full_name" },
  { title: "Email", key: "email" },
  { title: "Trạng thái", key: "status" },
  ...(props.canEnroll
    ? [{ title: "", key: "actions", sortable: false, align: "end" as const }]
    : []),
]);
const rows = computed(() =>
  roster.items.value.map((item, index) => ({ ...item, index: index + 1 })),
);

const exporter = useAction(() =>
  downloadBlob(
    api.GET("/course-classes/{course_class_id}/students/export", {
      params: { path: { course_class_id: props.classId } },
      parseAs: "blob",
    }),
    `danh-sach-${props.classCode}.csv`,
    ROSTER_MESSAGES,
  ),
);

const periodOptions = computed(() =>
  periods.items.value
    .filter((item) => !props.semesterId || item.semester_id === props.semesterId)
    .map((item) => ({ title: item.name, value: item.id })),
);

const crud = useCrud<RosterStudent>(["roster"], ["enrollments"], ["course-classes"]);
const mode = ref<"enroll" | "move">("enroll");
const fields = computed<FormField[]>(() => {
  const taken = new Set(roster.items.value.map((item) => item.student_id));
  const period: FormField = {
    key: "registration_period_id",
    label: "Đợt đăng ký",
    type: "select",
    items: periodOptions.value,
    wide: true,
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
        .filter((item) => item.student_status === "ACTIVE" && !taken.has(item.user_id))
        .map((item) => ({ title: item.student_code, value: item.user_id })),
    },
    period,
  ];
});

function enroll() {
  mode.value = "enroll";
  crud.create();
}

function move(item: RosterStudent) {
  mode.value = "move";
  crud.create();
  crud.editing.value = item;
}

async function save(values: FormValues) {
  const target = crud.editing.value;
  if (mode.value === "move" && target) {
    await ensure(
      api.PATCH("/enrollments/{id}", {
        params: { path: { id: target.enrollment_id } },
        body: { registration_period_id: String(values.registration_period_id) },
      }),
      MESSAGES,
    );
    return `Đã chuyển đợt đăng ký của ${target.full_name}.`;
  }
  await ensure(
    api.POST("/enrollments", {
      body: {
        student_id: String(values.student_id),
        registration_period_id: String(values.registration_period_id),
        course_class_id: props.classId,
      },
    }),
    MESSAGES,
  );
  return "Đã ghi danh sinh viên vào lớp.";
}

function cancel(item: RosterStudent) {
  crud.remove({
    title: "Huỷ ghi danh",
    message: `Huỷ ghi danh ${item.full_name} (${item.student_code}) khỏi lớp ${props.classCode}?`,
    confirmLabel: "Huỷ ghi danh",
    done: "Đã huỷ ghi danh.",
    action: () =>
      ensure(
        api.DELETE("/enrollments/{id}", { params: { path: { id: item.enrollment_id } } }),
        MESSAGES,
      ),
  });
}

async function exportCsv() {
  await exporter.run();
  if (exporter.failure.value) notice.show(exporter.failure.value);
}
</script>

<template>
  <DataPanel :icon="UsersRound" :subtitle="`${rows.length} sinh viên`" title="Danh sách sinh viên">
    <template #actions>
      <AppButton
        v-if="canEnroll"
        :prepend-icon="UserPlus"
        size="small"
        @click="enroll"
        tone="tonal"
      >
        Ghi danh
      </AppButton>
      <AppButton
        :loading="exporter.pending.value"
        :prepend-icon="Download"
        size="small"
        @click="exportCsv"
        tone="text"
      >
        Xuất CSV
      </AppButton>
    </template>
    <AppTable
      :empty-icon="UsersRound"
      empty-title="Lớp chưa có sinh viên"
      :failure="roster.failure.value"
      :headers="headers"
      item-value="enrollment_id"
      :items="rows"
      :loading="roster.isLoading.value"
      @retry="roster.refetch()"
    >
      <template #item.student_code="{ item }"
        ><span class="text-ink font-bold">{{ item.student_code }}</span></template
      >
      <template #item.status="{ item }">
        <StatusChip :status="ENROLLMENT_STATUS[item.status as EnrollmentStatus]" />
      </template>
      <template #item.actions="{ item }">
        <div class="flex justify-end gap-1">
          <AppButton
            :aria-label="`Đổi đợt đăng ký của ${item.full_name}`"
            :icon="ArrowLeftRight"
            size="small"
            @click="move(item)"
            tone="text"
          />
          <AppButton
            :aria-label="`Huỷ ghi danh ${item.full_name}`"
            :icon="UserX"
            size="small"
            @click="cancel(item)"
            tone="danger"
          />
        </div>
      </template>
    </AppTable>
    <EntityFormDialog
      v-model="crud.formOpen.value"
      :description="
        crud.editing.value
          ? `${crud.editing.value.full_name} · ${crud.editing.value.student_code}`
          : 'Ghi danh thay sinh viên vào lớp này.'
      "
      :fields="fields"
      :save="save"
      :title="mode === 'move' ? 'Đổi đợt đăng ký' : 'Ghi danh sinh viên'"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </DataPanel>
</template>
