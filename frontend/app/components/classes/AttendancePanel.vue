<script setup lang="ts">
import { CheckCheck, ClipboardCheck, RefreshCw } from "@lucide/vue";
import { computed, reactive, ref, watch } from "vue";
import { VBtn } from "vuetify/components/VBtn";
import { VBtnToggle } from "vuetify/components/VBtnToggle";
import { VTable } from "vuetify/components/VTable";
import { VTextField } from "vuetify/components/VTextField";

import {
  ATTENDANCE_STATUS,
  SESSION_STATUS,
  type Attendance,
  type AttendanceStatus,
} from "#shared/types/scheduling";
import { useRoster } from "@/components/classes/useRoster";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import { useAction } from "@/composables/useAction";
import { useFullList } from "@/composables/useFullList";
import { useNoticeStore } from "@/stores/notice";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { describeFailure, ensure, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import { formatDate, formatPeriods, isoDate } from "@/utils/format";

const MESSAGES = {
  403: "Bạn chỉ điểm danh được buổi học do mình phụ trách.",
  404: "Không tìm thấy buổi học hoặc sinh viên.",
  409: "Buổi học đã bị huỷ hoặc sinh viên đã được điểm danh.",
  422: "Sinh viên không thuộc lớp của buổi học này.",
};
const STATUSES = Object.keys(ATTENDANCE_STATUS) as AttendanceStatus[];
const TONE: Record<AttendanceStatus, string> = {
  PRESENT: "bg-success text-white",
  LATE: "bg-warning text-white",
  EXCUSED: "bg-info text-white",
  ABSENT: "bg-error text-white",
};

const props = defineProps<{ classId: string }>();

const session = useSessionStore();
const notice = useNoticeStore();
const roster = useRoster(() => props.classId);
const sessions = useFullList(
  () => ["class-sessions", props.classId],
  (page) =>
    unwrap(
      api.GET("/class-sessions", {
        params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: props.classId } },
      }),
    ),
);
const mine = computed(() =>
  [...sessions.items.value]
    .filter((item) => item.lecturer_id === session.user?.id)
    .sort(
      (a, b) =>
        a.session_date.localeCompare(b.session_date) || a.start_period_no - b.start_period_no,
    ),
);
const selectedId = ref<string | null>(null);
const selected = computed(() => mine.value.find((item) => item.id === selectedId.value) ?? null);
const options = computed(() =>
  mine.value.map((item) => ({
    title: `${formatDate(item.session_date)} · ${formatPeriods(item.start_period_no, item.end_period_no)}${item.topic ? ` · ${item.topic}` : ""}`,
    value: item.id,
    props: { subtitle: SESSION_STATUS[item.status].label },
  })),
);

watch(
  mine,
  (list) => {
    if (selectedId.value && list.some((item) => item.id === selectedId.value)) return;
    const today = isoDate(new Date());
    const past = list.filter((item) => item.session_date <= today);
    selectedId.value = (past.at(-1) ?? list[0])?.id ?? null;
  },
  { immediate: true },
);

const records = useFullList(
  () => ["attendance", selectedId.value ?? ""],
  (page) =>
    unwrap(
      api.GET("/attendance", {
        params: {
          query: { page, limit: MAX_PAGE_SIZE, class_session_id: selectedId.value ?? undefined },
        },
      }),
    ),
  () => selectedId.value !== null,
);
const byEnrollment = computed(
  () => new Map(records.items.value.map((item) => [item.enrollment_id, item])),
);
const students = computed(() => roster.items.value.filter((item) => item.status === "REGISTERED"));
const counts = computed(() => {
  const result: Record<AttendanceStatus, number> = { PRESENT: 0, LATE: 0, EXCUSED: 0, ABSENT: 0 };
  for (const record of records.items.value) result[record.status] += 1;
  return result;
});
const unmarked = computed(() =>
  students.value.filter((item) => !byEnrollment.value.has(item.enrollment_id)),
);
const locked = computed(() => selected.value?.status === "CANCELLED");

const notes = reactive<Record<string, string>>({});
const busy = reactive<Record<string, boolean>>({});
const errors = reactive<Record<string, string>>({});

async function mark(enrollmentId: string, change: { status?: AttendanceStatus; note?: string }) {
  const sessionId = selectedId.value;
  if (!sessionId || busy[enrollmentId]) return;
  const existing: Attendance | undefined = byEnrollment.value.get(enrollmentId);
  busy[enrollmentId] = true;
  delete errors[enrollmentId];
  try {
    if (existing) {
      await ensure(
        api.PATCH("/attendance/{class_session_id}/{enrollment_id}", {
          params: { path: { class_session_id: sessionId, enrollment_id: enrollmentId } },
          body: change,
        }),
        MESSAGES,
      );
    } else {
      await ensure(
        api.POST("/attendance", {
          body: {
            class_session_id: sessionId,
            enrollment_id: enrollmentId,
            status: change.status ?? "PRESENT",
            note: change.note ?? notes[enrollmentId] ?? "",
          },
        }),
        MESSAGES,
      );
    }
    await records.refetch();
  } catch (error) {
    errors[enrollmentId] = describeFailure(error);
  } finally {
    busy[enrollmentId] = false;
  }
}

function saveNote(enrollmentId: string) {
  const note = (notes[enrollmentId] ?? "").trim();
  const existing = byEnrollment.value.get(enrollmentId);
  if (!existing || existing.note === note) return;
  void mark(enrollmentId, { note });
}

const markAll = useAction(async () => {
  for (const student of unmarked.value) await mark(student.enrollment_id, { status: "PRESENT" });
  notice.show("Đã điểm danh có mặt cho các sinh viên chưa điểm danh.");
});

watch(selectedId, () => {
  for (const store of [notes, errors]) for (const key of Object.keys(store)) delete store[key];
});
watch(
  () => records.items.value,
  (items) => {
    for (const item of items)
      if (!(item.enrollment_id in notes)) notes[item.enrollment_id] = item.note;
  },
  { immediate: true },
);

const failure = computed(
  () => roster.failure.value ?? sessions.failure.value ?? records.failure.value,
);
</script>

<template>
  <DataPanel
    :icon="ClipboardCheck"
    :subtitle="`${mine.length} buổi do bạn phụ trách`"
    title="Điểm danh"
  >
    <template #actions>
      <AppSelect
        v-model="selectedId"
        class="w-80 max-w-full"
        hide-details
        :items="options"
        label="Buổi học"
        no-data-text="Chưa có buổi học"
      />
      <AppButton
        v-if="selected && !locked"
        :disabled="!unmarked.length"
        :loading="markAll.pending.value"
        :prepend-icon="CheckCheck"
        size="small"
        @click="markAll.run()"
        tone="tonal"
      >
        Tất cả có mặt
      </AppButton>
      <AppButton
        :loading="records.isLoading.value"
        :prepend-icon="RefreshCw"
        size="small"
        @click="records.refetch()"
        tone="text"
      >
        Làm mới
      </AppButton>
    </template>

    <ErrorState v-if="failure" :title="failure" @retry="sessions.refetch()" />
    <EmptyState
      v-else-if="!mine.length"
      description="Giáo vụ tạo buổi học từ lịch học của lớp; buổi học do bạn phụ trách sẽ hiện ở đây."
      :icon="ClipboardCheck"
      :loading="sessions.isLoading.value"
      title="Chưa có buổi học để điểm danh"
    />
    <template v-else-if="selected">
      <div class="border-line flex flex-wrap items-center gap-2 border-b px-5 py-3 text-xs sm:px-7">
        <span class="text-ink font-bold">{{ formatDate(selected.session_date) }}</span>
        <span class="text-ink-mute">·</span>
        <span
          v-for="status in STATUSES"
          :key="status"
          class="border-line text-ink-soft rounded-full border px-2.5 py-1 font-semibold"
        >
          {{ ATTENDANCE_STATUS[status].label }}: {{ counts[status] }}
        </span>
        <span class="border-line text-ink-soft rounded-full border px-2.5 py-1 font-semibold"
          >Chưa điểm danh: {{ unmarked.length }}</span
        >
      </div>
      <AppAlert v-if="locked" class="mx-5 mt-4 sm:mx-7" density="comfortable" type="info">
        Buổi học đã bị huỷ nên không thể điểm danh.
      </AppAlert>
      <div class="overflow-x-auto">
        <VTable class="text-ink bg-transparent text-[13px]" density="comfortable">
          <thead>
            <tr
              class="bg-canvas text-ink-mute text-[10px] font-extrabold tracking-[0.12em] uppercase"
            >
              <th class="text-left">Sinh viên</th>
              <th class="text-left">Trạng thái</th>
              <th class="text-left">Ghi chú</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in students" :key="student.enrollment_id">
              <td class="min-w-52">
                <p class="text-ink font-bold">{{ student.full_name }}</p>
                <p class="text-ink-mute text-xs">{{ student.student_code }}</p>
              </td>
              <td class="min-w-96 py-2">
                <VBtnToggle
                  :aria-label="`Trạng thái điểm danh của ${student.full_name}`"
                  class="rounded-control border-line h-9 border"
                  density="compact"
                  :disabled="locked || busy[student.enrollment_id]"
                  mandatory
                  :model-value="byEnrollment.get(student.enrollment_id)?.status"
                  @update:model-value="mark(student.enrollment_id, { status: $event })"
                >
                  <VBtn
                    v-for="status in STATUSES"
                    :key="status"
                    :class="
                      byEnrollment.get(student.enrollment_id)?.status === status
                        ? TONE[status]
                        : 'text-ink-soft'
                    "
                    class="px-3 text-xs font-bold normal-case"
                    :value="status"
                  >
                    {{ ATTENDANCE_STATUS[status].label }}
                  </VBtn>
                </VBtnToggle>
                <p v-if="errors[student.enrollment_id]" class="text-error mt-1 text-[11px]">
                  {{ errors[student.enrollment_id] }}
                </p>
              </td>
              <td class="min-w-56">
                <VTextField
                  v-model="notes[student.enrollment_id]"
                  :aria-label="`Ghi chú điểm danh của ${student.full_name}`"
                  color="primary"
                  density="compact"
                  :disabled="locked || !byEnrollment.has(student.enrollment_id)"
                  hide-details
                  maxlength="255"
                  :placeholder="
                    byEnrollment.has(student.enrollment_id)
                      ? 'Thêm ghi chú'
                      : 'Chọn trạng thái trước'
                  "
                  rounded="lg"
                  single-line
                  variant="outlined"
                  @blur="saveNote(student.enrollment_id)"
                  @keydown.enter.prevent="saveNote(student.enrollment_id)"
                />
              </td>
            </tr>
          </tbody>
        </VTable>
      </div>
    </template>
  </DataPanel>
</template>
