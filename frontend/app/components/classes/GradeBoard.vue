<script setup lang="ts">
import { ClipboardCheck, FileUp, Lock, RefreshCw, Table2 } from "@lucide/vue";
import { useQueryCache } from "@pinia/colada";
import { computed, reactive, ref } from "vue";
import { VTable } from "vuetify/components/VTable";
import { VTextField } from "vuetify/components/VTextField";

import { componentIssues, PASS_SCORE, type Grade } from "#shared/types/grading";
import { GRADING_STATUS, type CourseClass } from "#shared/types/scheduling";
import GradeImportDialog from "@/components/classes/GradeImportDialog.vue";
import { useClassGrades, useGradeComponents } from "@/components/classes/useGradeComponents";
import { useRoster } from "@/components/classes/useRoster";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useConfirm } from "@/composables/useConfirm";
import { useNoticeStore } from "@/stores/notice";
import { api } from "@/utils/api";
import { describeFailure, ensure } from "@/utils/api-errors";
import { formatNumber } from "@/utils/format";

const MESSAGES = {
  403: "Bạn không phụ trách lớp này.",
  404: "Không tìm thấy điểm hoặc thành phần điểm.",
  409: "Lớp đã chốt điểm hoặc sinh viên không còn trong lớp.",
  422: "Điểm phải nằm trong khoảng 0–10, tối đa hai chữ số thập phân.",
};
const FINALIZE_MESSAGES = {
  409: "Chưa đủ điều kiện chốt điểm: lớp phải ở trạng thái Đã đóng, thành phần điểm hợp lệ và mọi sinh viên đủ điểm.",
};

const props = defineProps<{ courseClass: CourseClass; editable: boolean }>();

const queryCache = useQueryCache();
const notice = useNoticeStore();
const classId = computed(() => props.courseClass.id);
const roster = useRoster(classId);
const components = useGradeComponents(classId);
const grades = useClassGrades(classId);

const finalized = computed(() => props.courseClass.grading_status === "FINALIZED");
const canEdit = computed(
  () => props.editable && !finalized.value && props.courseClass.status !== "CANCELLED",
);
const students = computed(() => roster.items.value.filter((item) => item.status !== "CANCELLED"));

const key = (enrollment: string, component: string) => `${enrollment}:${component}`;
const stored = computed(() => {
  const map = new Map<string, Grade>();
  for (const grade of grades.items.value)
    map.set(key(grade.enrollment_id, grade.grade_component_id), grade);
  return map;
});
const drafts = reactive<Record<string, string>>({});
const saving = reactive<Record<string, boolean>>({});
const errors = reactive<Record<string, string>>({});

function display(enrollment: string, component: string) {
  const id = key(enrollment, component);
  if (id in drafts) return drafts[id];
  const grade = stored.value.get(id);
  return grade ? String(Number(grade.score)) : "";
}

function total(enrollment: string): number | null {
  let sum = 0;
  for (const component of components.items.value) {
    const grade = stored.value.get(key(enrollment, component.id));
    if (!grade) return null;
    sum += (Number(grade.score) * Number(component.weight)) / 100;
  }
  return components.items.value.length ? Math.round(sum * 100) / 100 : null;
}

const missing = computed(
  () => students.value.length * components.items.value.length - grades.items.value.length,
);
const issues = computed(() => {
  const list = componentIssues(components.items.value);
  if (props.courseClass.status !== "CLOSED")
    list.unshift("Lớp phải ở trạng thái Đã đóng (giáo vụ đóng lớp).");
  if (!students.value.length) list.push("Lớp chưa có sinh viên.");
  if (missing.value > 0) list.push(`Còn ${missing.value} ô điểm chưa nhập.`);
  return list;
});

function refreshGrades() {
  void queryCache.invalidateQueries({ key: ["grades", classId.value] }).catch(() => {});
}

async function commit(enrollment: string, component: string) {
  const id = key(enrollment, component);
  if (!(id in drafts) || saving[id]) return;
  const raw = (drafts[id] ?? "").trim().replace(",", ".");
  const existing = stored.value.get(id);
  delete errors[id];
  if (raw === "" && !existing) {
    delete drafts[id];
    return;
  }
  const score = Number(raw);
  if (
    raw !== "" &&
    (!Number.isFinite(score) || score < 0 || score > 10 || !/^\d+(\.\d{1,2})?$/.test(raw))
  ) {
    errors[id] = "0–10, tối đa 2 chữ số thập phân";
    return;
  }
  if (existing && raw !== "" && Number(existing.score) === score) {
    delete drafts[id];
    return;
  }
  saving[id] = true;
  try {
    const path = { enrollment_id: enrollment, grade_component_id: component };
    if (raw === "") {
      await ensure(
        api.DELETE("/grades/{enrollment_id}/{grade_component_id}", { params: { path } }),
        MESSAGES,
      );
    } else if (existing) {
      await ensure(
        api.PATCH("/grades/{enrollment_id}/{grade_component_id}", {
          params: { path },
          body: { score },
        }),
        MESSAGES,
      );
    } else {
      await ensure(api.POST("/grades", { body: { ...path, score } }), MESSAGES);
    }
    await grades.refetch();
    delete drafts[id];
  } catch (error) {
    errors[id] = describeFailure(error);
  } finally {
    saving[id] = false;
  }
}

const importOpen = ref(false);
const confirm = useConfirm();

function onImported(message: string) {
  notice.show(message);
  refreshGrades();
}

function finalize() {
  confirm.ask({
    title: "Chốt điểm lớp học phần",
    message: `Chốt điểm lớp ${props.courseClass.class_code}? Sau khi chốt, điểm tổng kết được công bố cho sinh viên và không thể sửa.`,
    confirmLabel: "Chốt điểm",
    action: async () => {
      await ensure(
        api.POST("/grades/classes/{course_class_id}/finalize", {
          params: { path: { course_class_id: classId.value } },
        }),
        FINALIZE_MESSAGES,
      );
      notice.show("Đã chốt điểm lớp học phần.");
      for (const prefix of [["course-classes"], ["teaching"], ["grades", classId.value]]) {
        void queryCache.invalidateQueries({ key: prefix }).catch(() => {});
      }
    },
  });
}

const failure = computed(
  () => roster.failure.value ?? components.failure.value ?? grades.failure.value,
);
const loading = computed(
  () => roster.isLoading.value || components.isLoading.value || grades.isLoading.value,
);
</script>

<template>
  <DataPanel
    :icon="Table2"
    :subtitle="GRADING_STATUS[courseClass.grading_status].label"
    title="Bảng điểm"
  >
    <template #actions>
      <StatusChip :status="GRADING_STATUS[courseClass.grading_status]" />
      <template v-if="canEdit">
        <AppButton :prepend-icon="FileUp" size="small" @click="importOpen = true" tone="tonal"
          >Nhập từ tệp</AppButton
        >
        <AppButton
          :disabled="issues.length > 0"
          :prepend-icon="ClipboardCheck"
          size="small"
          @click="finalize"
          tone="primary"
        >
          Chốt điểm
        </AppButton>
      </template>
      <AppButton
        :loading="loading"
        :prepend-icon="RefreshCw"
        size="small"
        @click="grades.refetch()"
        tone="text"
      >
        Làm mới
      </AppButton>
    </template>

    <AppAlert v-if="finalized" class="mx-5 mt-4 sm:mx-7" density="comfortable" type="info">
      <span class="inline-flex items-center gap-2"
        ><Lock aria-hidden="true" :size="14" /> Điểm đã được chốt và công bố cho sinh viên.</span
      >
    </AppAlert>
    <AppAlert
      v-else-if="editable && issues.length"
      class="mx-5 mt-4 sm:mx-7"
      density="comfortable"
      type="warning"
    >
      <p class="font-bold">Chưa thể chốt điểm:</p>
      <ul class="mt-1 list-disc pl-5">
        <li v-for="issue in issues" :key="issue">{{ issue }}</li>
      </ul>
    </AppAlert>

    <ErrorState v-if="failure" :title="failure" @retry="grades.refetch()" />
    <EmptyState
      v-else-if="!components.items.value.length || !students.length"
      description="Bảng điểm hiển thị khi lớp có sinh viên và thành phần điểm."
      :icon="Table2"
      :loading="loading"
      title="Chưa có dữ liệu điểm"
    />
    <div v-else class="overflow-x-auto">
      <VTable class="text-ink bg-transparent text-[13px]" density="comfortable">
        <thead>
          <tr
            class="bg-canvas text-ink-mute text-[10px] font-extrabold tracking-[0.12em] uppercase"
          >
            <th class="min-w-56 text-left">Sinh viên</th>
            <th
              v-for="component in components.items.value"
              :key="component.id"
              class="min-w-28 text-center"
            >
              {{ component.name }}
              <span class="block font-semibold tracking-normal normal-case"
                >{{ formatNumber(component.weight) }}%</span
              >
            </th>
            <th class="min-w-24 text-center">{{ finalized ? "Tổng kết" : "Tạm tính" }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in students" :key="student.enrollment_id">
            <td>
              <p class="text-ink font-bold">{{ student.full_name }}</p>
              <p class="text-ink-mute text-xs">{{ student.student_code }}</p>
            </td>
            <td v-for="component in components.items.value" :key="component.id" class="text-center">
              <VTextField
                v-if="canEdit"
                :aria-label="`${component.name} của ${student.full_name}`"
                class="mx-auto w-20 [&_input]:text-center"
                :class="saving[`${student.enrollment_id}:${component.id}`] ? 'opacity-50' : ''"
                color="primary"
                density="compact"
                :error="Boolean(errors[`${student.enrollment_id}:${component.id}`])"
                hide-details
                inputmode="decimal"
                :model-value="display(student.enrollment_id, component.id)"
                rounded="lg"
                single-line
                :title="errors[`${student.enrollment_id}:${component.id}`]"
                variant="outlined"
                @blur="commit(student.enrollment_id, component.id)"
                @keydown.enter.prevent="commit(student.enrollment_id, component.id)"
                @update:model-value="drafts[`${student.enrollment_id}:${component.id}`] = $event"
              />
              <span v-else class="font-semibold">{{
                display(student.enrollment_id, component.id) || "—"
              }}</span>
              <p
                v-if="errors[`${student.enrollment_id}:${component.id}`]"
                class="text-error mt-1 text-[11px]"
              >
                {{ errors[`${student.enrollment_id}:${component.id}`] }}
              </p>
            </td>
            <td class="text-center">
              <span
                v-if="total(student.enrollment_id) !== null"
                class="font-extrabold"
                :class="
                  (total(student.enrollment_id) ?? 0) >= PASS_SCORE ? 'text-success' : 'text-error'
                "
              >
                {{ formatNumber(total(student.enrollment_id)) }}
              </span>
              <span v-else class="text-ink-mute">—</span>
            </td>
          </tr>
        </tbody>
      </VTable>
    </div>

    <GradeImportDialog
      v-model="importOpen"
      :class-code="courseClass.class_code"
      :class-id="courseClass.id"
      @imported="onImported"
    />
    <ConfirmDialog v-model="confirm.open.value" v-bind="confirm.options" />
  </DataPanel>
</template>
