<script setup lang="ts">
import { CalendarClock, CircleCheck, NotebookPen, Plus, RefreshCw, Search } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { refDebounced } from "@vueuse/core";
import { computed, ref, watch } from "vue";

import type { CourseClass } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import { useCourses, useRegistrationPeriods, useSemesters } from "@/composables/useCatalog";
import { useConfirm } from "@/composables/useConfirm";
import { usePagedList } from "@/composables/usePagedList";
import { useRefresh } from "@/composables/useRefresh";
import { api } from "@/utils/api";
import { ensure, fetchAll, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";
import { formatDateTime } from "@/utils/format";

definePage({ meta: { roles: ["STUDENT"], title: "Đăng ký học phần" } });

const MESSAGES = {
  403: "Hồ sơ sinh viên của bạn không ở trạng thái đang học.",
  404: "Không tìm thấy lớp hoặc đợt đăng ký.",
  409: "Không đăng ký được: lớp đã đủ chỗ, bạn đã đăng ký học phần này, trùng lịch hoặc vượt số tín chỉ tối đa.",
  422: "Bạn chưa đạt điều kiện tiên quyết hoặc đợt đăng ký không áp dụng cho lớp này.",
};

const periods = useRegistrationPeriods();
const semesters = useSemesters();
const courses = useCourses();
const open = computed(() => periods.items.value.filter((item) => item.status === "OPEN"));
const periodId = ref<string | null>(null);
watch(
  open,
  (list) => {
    if (!list.some((item) => item.id === periodId.value)) periodId.value = list[0]?.id ?? null;
  },
  { immediate: true },
);
const period = computed(() => open.value.find((item) => item.id === periodId.value) ?? null);

const mine = useQuery({
  key: () => ["my", "enrollments", "semester", period.value?.semester_id ?? ""],
  enabled: () => period.value !== null,
  query: () =>
    fetchAll((page) =>
      unwrap(
        api.GET("/my/enrollments", {
          params: { query: { page, limit: MAX_PAGE_SIZE, semester_id: period.value!.semester_id } },
        }),
      ),
    ),
});
const registered = computed(() =>
  (mine.data.value ?? []).filter((item) => item.status !== "CANCELLED"),
);
const registeredClasses = computed(
  () => new Set(registered.value.map((item) => item.course_class_id)),
);
const registeredCourses = computed(() => new Set(registered.value.map((item) => item.course_id)));
const credits = computed(() =>
  registered.value.reduce((sum, item) => sum + (item.credits ?? 0), 0),
);

const search = ref<string | null>("");
const term = refDebounced(search, 350);
const courseId = ref<string | null>(null);
const list = usePagedList({
  key: ["course-classes", "open"],
  enabled: () => period.value !== null,
  filters: () => ({
    semester_id: period.value?.semester_id,
    status: "OPEN" as const,
    course_id: courseId.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/course-classes", { params: { query } })),
});

const headers = [
  { title: "Lớp học phần", key: "class_code" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Sĩ số tối đa", key: "capacity", align: "end" as const },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const refresh = useRefresh(["my"], ["course-classes", "open"]);
const confirm = useConfirm();

function register(item: CourseClass) {
  const current = period.value;
  if (!current) return;
  const course = courses.byId.value.get(item.course_id);
  confirm.ask({
    title: "Đăng ký lớp học phần",
    message: `Đăng ký lớp ${item.class_code}${course ? ` – ${course.name} (${course.credits} tín chỉ)` : ""}?`,
    confirmLabel: "Đăng ký",
    action: async () => {
      await ensure(
        api.POST("/my/enrollments", {
          body: { course_class_id: item.id, registration_period_id: current.id },
        }),
        MESSAGES,
      );
      refresh(`Đã đăng ký lớp ${item.class_code}.`);
    },
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Chọn lớp học phần đang mở trong đợt đăng ký. Hệ thống kiểm tra sĩ số, điều kiện tiên quyết và số tín chỉ tối đa."
      eyebrow="Học tập"
      title="Đăng ký học phần"
    >
      <template #actions>
        <AppButton :prepend-icon="CircleCheck" to="/student/enrollments" tone="tonal"
          >Lớp đã đăng ký</AppButton
        >
      </template>
    </PageHeader>

    <EmptyState
      v-if="!open.length"
      description="Hiện chưa có đợt đăng ký nào đang mở. Theo dõi thông báo từ phòng đào tạo."
      :icon="CalendarClock"
      :loading="periods.isLoading.value"
      title="Chưa đến thời gian đăng ký"
    />
    <template v-else-if="period">
      <section
        class="border-line bg-card mb-6 grid gap-4 rounded-3xl border p-5 sm:grid-cols-[1fr_auto] sm:items-center sm:p-7"
      >
        <div>
          <AppSelect
            v-if="open.length > 1"
            v-model="periodId"
            class="mb-3 max-w-md"
            hide-details
            :items="open.map((item) => ({ title: item.name, value: item.id }))"
            label="Đợt đăng ký"
          />
          <p v-else class="text-ink text-lg font-extrabold">{{ period.name }}</p>
          <p class="text-ink-soft text-sm">
            {{ semesters.label(period.semester_id) }} · mở đến {{ formatDateTime(period.end_at) }} ·
            huỷ trước
            {{ formatDateTime(period.cancel_until) }}
          </p>
        </div>
        <div class="bg-brand-50 rounded-2xl px-5 py-3 text-center">
          <p class="text-brand-700 text-[11px] font-extrabold tracking-[0.12em] uppercase">
            Tín chỉ đã đăng ký
          </p>
          <p class="text-brand-800 text-2xl font-extrabold">
            {{ credits }} / {{ period.max_credits }}
          </p>
        </div>
      </section>
      <AppAlert v-if="credits >= period.max_credits" class="mb-6" type="warning">
        Bạn đã đạt số tín chỉ tối đa của đợt này.
      </AppAlert>

      <DataPanel
        :icon="NotebookPen"
        :subtitle="`${list.total.value} lớp đang mở`"
        title="Tra cứu lớp học phần"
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
            label="Tìm mã lớp, mã hoặc tên học phần"
            :maxlength="100"
            :prepend-inner-icon="Search"
          />
          <AppSelect
            v-model="courseId"
            clearable
            hide-details
            :items="courses.options.value"
            label="Học phần"
            searchable
          />
        </div>
        <AppDataTable
          v-model:limit="list.limit.value"
          v-model:page="list.page.value"
          :empty-icon="NotebookPen"
          empty-title="Không có lớp phù hợp"
          :failure="list.failure.value"
          :headers="headers"
          :items="list.items.value"
          :loading="list.isLoading.value"
          :total="list.total.value"
          @retry="list.refetch()"
        >
          <template #item.class_code="{ item }">
            <div class="py-3">
              <p class="text-ink font-bold">{{ item.class_code }}</p>
              <p class="text-ink-mute text-xs">{{ courses.label(item.course_id) }}</p>
            </div>
          </template>
          <template #item.credits="{ item }">{{
            courses.byId.value.get(item.course_id)?.credits ?? "—"
          }}</template>
          <template #item.actions="{ item }">
            <span
              v-if="registeredClasses.has(item.id)"
              class="text-success inline-flex items-center gap-1 text-xs font-bold"
            >
              <CircleCheck aria-hidden="true" :size="14" /> Đã đăng ký
            </span>
            <span v-else-if="registeredCourses.has(item.course_id)" class="text-ink-mute text-xs"
              >Đã đăng ký lớp khác</span
            >
            <AppButton
              v-else
              :aria-label="`Đăng ký lớp ${item.class_code}`"
              :prepend-icon="Plus"
              size="small"
              @click="register(item)"
              tone="primary"
            >
              Đăng ký
            </AppButton>
          </template>
        </AppDataTable>
      </DataPanel>
    </template>

    <ConfirmDialog v-model="confirm.open.value" v-bind="confirm.options" />
  </div>
</template>
