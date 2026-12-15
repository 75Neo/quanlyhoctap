<script setup lang="ts">
import { Eye, ListChecks, RefreshCw, Search, XCircle } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";

import {
  COURSE_RESULT,
  ENROLLMENT_STATUS,
  type Enrollment,
  type EnrollmentStatus,
} from "#shared/types/enrollment";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useRegistrationPeriods, useSemesters } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { describeFailure, ensure, unwrap } from "@/utils/api-errors";
import { choices } from "@/utils/form";
import { formatDateTime, formatNumber, lecturerNames } from "@/utils/format";

definePage({ meta: { roles: ["STUDENT"], title: "Lớp đã đăng ký" } });

const MESSAGES = {
  404: "Không tìm thấy lượt đăng ký.",
  409: "Đã quá hạn huỷ hoặc đợt đăng ký đã đóng.",
};

const semesters = useSemesters();
const periods = useRegistrationPeriods();
const semesterId = ref<string | null>(null);
const status = ref<EnrollmentStatus | null>(null);
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const list = usePagedList({
  key: ["my", "enrollments"],
  filters: () => ({
    semester_id: semesterId.value ?? undefined,
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/my/enrollments", { params: { query } })),
});
const summary = useQuery({
  key: ["my", "enrollments", "summary"],
  query: () => unwrap(api.GET("/my/enrollments/summary")),
});

const stats = computed(() => {
  const data = summary.data.value;
  return [
    { label: "Tổng lượt", value: data?.total },
    { label: "Đang học", value: data?.registered },
    { label: "Hoàn thành", value: data?.completed },
    { label: "Đã huỷ", value: data?.cancelled },
  ];
});

const headers = [
  { title: "Lớp học phần", key: "class_code" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Học kỳ", key: "semester_id" },
  { title: "Trạng thái", key: "status" },
  { title: "Kết quả", key: "result" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

function cancellable(item: Enrollment) {
  if (item.status !== "REGISTERED") return false;
  const period = periods.byId.value.get(item.registration_period_id);
  return !period || (period.status === "OPEN" && new Date(period.cancel_until) > new Date());
}

const crud = useCrud<Enrollment>(["my"], ["course-classes", "open"]);
function cancel(item: Enrollment) {
  crud.remove({
    title: "Huỷ đăng ký",
    message: `Huỷ đăng ký lớp ${item.class_code ?? ""} – ${item.course_name ?? ""}?`,
    confirmLabel: "Huỷ đăng ký",
    done: "Đã huỷ đăng ký lớp học phần.",
    action: () =>
      ensure(api.DELETE("/my/enrollments/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}

const detailOpen = ref(false);
const detailId = ref<string | null>(null);
useReturnFocus(detailOpen);
const detail = useQuery({
  key: () => ["my", "enrollments", "detail", detailId.value ?? ""],
  enabled: () => detailOpen.value && detailId.value !== null,
  query: () =>
    unwrap(
      api.GET("/my/enrollments/{id}", { params: { path: { id: detailId.value! } } }),
      MESSAGES,
    ),
});
const detailFailure = computed(() =>
  detail.error.value ? describeFailure(detail.error.value) : null,
);

function showDetail(item: Enrollment) {
  detailId.value = item.id;
  detailOpen.value = true;
}
</script>

<template>
  <div>
    <PageHeader
      description="Các lớp học phần bạn đã đăng ký qua từng học kỳ."
      eyebrow="Học tập"
      title="Lớp đã đăng ký"
    >
      <template #actions>
        <AppButton to="/student/registration" tone="primary">Đăng ký thêm</AppButton>
      </template>
    </PageHeader>

    <dl class="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
      <div
        v-for="stat in stats"
        :key="stat.label"
        class="border-line bg-card rounded-2xl border p-4"
      >
        <dt class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
          {{ stat.label }}
        </dt>
        <dd class="text-ink mt-1 text-2xl font-extrabold">{{ stat.value ?? "—" }}</dd>
      </div>
    </dl>

    <DataPanel
      :icon="ListChecks"
      :subtitle="`${list.total.value} lượt đăng ký`"
      title="Danh sách lớp"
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
          label="Tìm mã lớp, mã hoặc tên học phần"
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
          :items="choices(ENROLLMENT_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="ListChecks"
        :empty-title="
          term?.trim() || semesterId || status ? 'Không có lớp phù hợp' : 'Bạn chưa đăng ký lớp nào'
        "
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.class_code="{ item }">
          <div class="py-3">
            <p class="text-ink font-bold">{{ item.class_code ?? "—" }}</p>
            <p class="text-ink-mute text-xs">{{ item.course_code }} · {{ item.course_name }}</p>
          </div>
        </template>
        <template #item.credits="{ item }">{{ item.credits ?? "—" }}</template>
        <template #item.semester_id="{ item }">{{ semesters.label(item.semester_id) }}</template>
        <template #item.status="{ item }"
          ><StatusChip :status="ENROLLMENT_STATUS[item.status]"
        /></template>
        <template #item.result="{ item }">
          <span v-if="item.final_score !== null" class="mr-2 font-semibold"
            >{{ formatNumber(item.final_score) }} · {{ item.letter_grade }}</span
          >
          <StatusChip v-if="item.result" :status="COURSE_RESULT[item.result]" />
          <span v-else-if="item.final_score === null" class="text-ink-mute">—</span>
        </template>
        <template #item.actions="{ item }">
          <div class="flex justify-end gap-1">
            <AppButton
              :aria-label="`Xem chi tiết lớp ${item.class_code}`"
              :icon="Eye"
              size="small"
              @click="showDetail(item)"
              tone="text"
            />
            <AppButton
              v-if="cancellable(item)"
              :aria-label="`Huỷ đăng ký lớp ${item.class_code}`"
              :icon="XCircle"
              size="small"
              @click="cancel(item)"
              tone="danger"
            />
          </div>
        </template>
      </AppDataTable>
    </DataPanel>

    <VDialog v-model="detailOpen" aria-label="Chi tiết đăng ký" max-width="520">
      <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
        <VCardTitle class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          {{ detail.data.value?.class_code ?? "Chi tiết đăng ký" }}
        </VCardTitle>
        <VCardText class="text-ink-soft text-sm">
          <AppAlert v-if="detailFailure" type="error">{{ detailFailure }}</AppAlert>
          <dl v-else-if="detail.data.value" class="grid grid-cols-[9rem_1fr] gap-x-4 gap-y-2">
            <dt class="text-ink font-bold">Học phần</dt>
            <dd>{{ detail.data.value.course_code }} · {{ detail.data.value.course_name }}</dd>
            <dt class="text-ink font-bold">Tín chỉ</dt>
            <dd>{{ detail.data.value.credits ?? "—" }}</dd>
            <dt class="text-ink font-bold">Học kỳ</dt>
            <dd>{{ semesters.label(detail.data.value.semester_id) }}</dd>
            <dt class="text-ink font-bold">Giảng viên</dt>
            <dd>
              {{ lecturerNames(detail.data.value.lecturers) }}
            </dd>
            <dt class="text-ink font-bold">Đợt đăng ký</dt>
            <dd>{{ periods.label(detail.data.value.registration_period_id) }}</dd>
            <dt class="text-ink font-bold">Đăng ký lúc</dt>
            <dd>{{ formatDateTime(detail.data.value.registered_at) }}</dd>
            <template v-if="detail.data.value.cancelled_at">
              <dt class="text-ink font-bold">Huỷ lúc</dt>
              <dd>{{ formatDateTime(detail.data.value.cancelled_at) }}</dd>
            </template>
            <dt class="text-ink font-bold">Trạng thái</dt>
            <dd><StatusChip :status="ENROLLMENT_STATUS[detail.data.value.status]" /></dd>
          </dl>
          <p v-else>Đang tải…</p>
        </VCardText>
        <VCardActions class="px-6 pb-5">
          <VSpacer />
          <AppButton @click="detailOpen = false" tone="text">Đóng</AppButton>
        </VCardActions>
      </VCard>
    </VDialog>
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
