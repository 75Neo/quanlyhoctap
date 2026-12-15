<script setup lang="ts">
import { CircleCheck, CircleDashed, RefreshCw, Route, Search } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed, ref } from "vue";
import { VProgressLinear } from "vuetify/components/VProgressLinear";

import DataPanel from "@/components/DataPanel.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTable from "@/components/ui/AppTable.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { formatNumber } from "@/utils/format";
import { foldSearch } from "@/utils/search";

definePage({ meta: { roles: ["STUDENT"], title: "Tiến độ đào tạo" } });

const search = ref<string | null>(null);
const completed = ref<boolean | null>(null);
const completionOptions = [
  { title: "Đã đạt", value: true },
  { title: "Chưa đạt", value: false },
];

const query = useQuery({
  key: ["my", "learning-progress", "curriculum"],
  query: () =>
    unwrap(api.GET("/my/learning-progress/curriculum"), {
      404: "Bạn chưa được gán chương trình đào tạo. Liên hệ phòng đào tạo.",
    }),
});
const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
const progress = computed(() => query.data.value?.curriculum);
const courses = computed(() =>
  [...(query.data.value?.courses ?? [])].sort(
    (a, b) =>
      a.recommended_semester - b.recommended_semester || a.course_code.localeCompare(b.course_code),
  ),
);

const items = computed(() => {
  const term = foldSearch(search.value?.trim() ?? "");
  return courses.value.filter(
    (item) =>
      (completed.value === null || item.completed === completed.value) &&
      (!term || foldSearch(`${item.course_code} ${item.course_name}`).includes(term)),
  );
});

const stats = computed(() => {
  const value = progress.value;
  if (!value) return [];
  return [
    { label: "Tín chỉ tích luỹ", value: `${value.earned_credits} / ${value.total_credits}` },
    { label: "Còn lại", value: value.remaining_credits },
    {
      label: "Bắt buộc đã đạt",
      value: `${value.required_completed_credits} / ${value.required_credits}`,
    },
    { label: "Tự chọn đã đạt", value: value.elective_completed_credits },
  ];
});

const headers = [
  { title: "Học kỳ", key: "recommended_semester" },
  { title: "Học phần", key: "course_name" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Loại", key: "is_required" },
  { title: "Nhóm", key: "course_group" },
  { title: "Tình trạng", key: "completed" },
];
</script>

<template>
  <div>
    <PageHeader
      description="Mức độ hoàn thành chương trình đào tạo dựa trên các học phần bạn đã đạt."
      eyebrow="Học tập"
      title="Tiến độ đào tạo"
    >
      <template #actions>
        <AppButton
          :loading="query.isLoading.value"
          :prepend-icon="RefreshCw"
          @click="query.refetch()"
          tone="text"
          >Làm mới</AppButton
        >
      </template>
    </PageHeader>

    <ErrorState v-if="failure" :title="failure" @retry="query.refetch()" />
    <template v-else-if="progress">
      <section class="border-line bg-card mb-6 rounded-3xl border p-5 sm:p-7">
        <p class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
          Chương trình
        </p>
        <p class="text-ink mt-1 text-xl font-extrabold">{{ progress.name }}</p>
        <div class="mt-5 flex items-center gap-4">
          <VProgressLinear
            :aria-label="`Hoàn thành ${formatNumber(progress.completion_percentage)}%`"
            bg-color="primary"
            class="flex-1 rounded-full"
            color="primary"
            height="12"
            :model-value="progress.completion_percentage"
            rounded
          />
          <span class="text-brand-800 text-lg font-extrabold"
            >{{ formatNumber(progress.completion_percentage) }}%</span
          >
        </div>
        <dl class="mt-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
          <div v-for="stat in stats" :key="stat.label">
            <dt class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
              {{ stat.label }}
            </dt>
            <dd class="text-ink mt-1 text-xl font-extrabold">{{ stat.value }}</dd>
          </div>
        </dl>
      </section>

      <DataPanel
        :icon="Route"
        :subtitle="`${courses.filter((item) => item.completed).length} / ${courses.length} học phần đã đạt`"
        title="Học phần trong chương trình"
      >
        <div
          class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7 lg:grid-cols-3"
        >
          <AppTextField
            v-model="search"
            clearable
            hide-details
            label="Tìm mã hoặc tên học phần"
            :prepend-inner-icon="Search"
          />
          <AppSelect
            v-model="completed"
            clearable
            hide-details
            :items="completionOptions"
            label="Tình trạng"
          />
        </div>
        <AppTable
          :empty-icon="Route"
          :empty-description="courses.length ? 'Thử đổi từ khóa hoặc bỏ bớt bộ lọc.' : undefined"
          :empty-title="
            courses.length ? 'Không tìm thấy học phần phù hợp' : 'Chương trình chưa có học phần'
          "
          :headers="headers"
          item-value="course_id"
          :items="items"
          :loading="query.isLoading.value"
        >
          <template #item.recommended_semester="{ item }"
            >HK {{ item.recommended_semester }}</template
          >
          <template #item.course_name="{ item }">
            <span class="text-ink font-semibold"
              >{{ item.course_code }} · {{ item.course_name }}</span
            >
          </template>
          <template #item.is_required="{ item }">{{
            item.is_required ? "Bắt buộc" : "Tự chọn"
          }}</template>
          <template #item.course_group="{ item }">{{ item.course_group || "—" }}</template>
          <template #item.completed="{ item }">
            <span
              v-if="item.completed"
              class="text-success inline-flex items-center gap-1 font-bold"
            >
              <CircleCheck aria-hidden="true" :size="15" /> Đã đạt
            </span>
            <span v-else class="text-ink-mute inline-flex items-center gap-1">
              <CircleDashed aria-hidden="true" :size="15" /> Chưa đạt
            </span>
          </template>
        </AppTable>
      </DataPanel>
    </template>
    <StatusChip
      v-else-if="query.isLoading.value"
      :status="{ label: 'Đang tải…', tone: 'neutral' }"
    />
  </div>
</template>
