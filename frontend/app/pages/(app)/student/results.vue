<script setup lang="ts">
import { ChartNoAxesColumn, Eye, RefreshCw, Search } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed, ref } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";
import { VTable } from "vuetify/components/VTable";

import { COURSE_RESULT, type CourseResult } from "#shared/types/enrollment";
import type { PublishedResult } from "#shared/types/grading";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTable from "@/components/ui/AppTable.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useSemesters } from "@/composables/useCatalog";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { choices } from "@/utils/form";
import { formatNumber, lecturerNames } from "@/utils/format";
import { foldSearch } from "@/utils/search";

definePage({ meta: { roles: ["STUDENT"], title: "Kết quả học tập" } });

const semesters = useSemesters();
const semesterId = ref<string | null>(null);
const search = ref<string | null>(null);
const result = ref<CourseResult | null>(null);
const params = computed(() => ({ query: { semester_id: semesterId.value ?? undefined } }));

const results = useQuery({
  key: () => ["my", "results", semesterId.value ?? "all"],
  query: () => unwrap(api.GET("/my/results", { params: params.value })),
});
const summary = useQuery({
  key: () => ["my", "academic-summary", semesterId.value ?? "all"],
  query: () => unwrap(api.GET("/my/academic-summary", { params: params.value })),
});
const failure = computed(() => (results.error.value ? describeFailure(results.error.value) : null));

const publishedResults = computed(() => results.data.value ?? []);
const items = computed(() => {
  const term = foldSearch(search.value?.trim() ?? "");
  return publishedResults.value.filter(
    (item) =>
      (!result.value || item.result === result.value) &&
      (!term ||
        foldSearch(`${item.course_code} ${item.course_name} ${item.class_code}`).includes(term)),
  );
});

const stats = computed(() => [
  {
    label: semesterId.value ? "GPA học kỳ (thang 4)" : "GPA tích luỹ (thang 4)",
    value: summary.data.value?.gpa_4 ? formatNumber(summary.data.value.gpa_4) : "—",
  },
  { label: "Tín chỉ đạt", value: summary.data.value?.earned_credits ?? "—" },
  { label: "Học phần đã có điểm", value: summary.data.value?.published_courses ?? "—" },
]);

const headers = [
  { title: "Học phần", key: "course_name" },
  { title: "Tín chỉ", key: "credits", align: "end" as const },
  { title: "Học kỳ", key: "semester_id" },
  { title: "Điểm hệ 10", key: "final_score", align: "end" as const },
  { title: "Điểm chữ", key: "letter_grade", align: "center" as const },
  { title: "Kết quả", key: "result" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const detailOpen = ref(false);
const detailClass = ref<string | null>(null);
useReturnFocus(detailOpen);
const detail = useQuery({
  key: () => ["my", "results", "detail", detailClass.value ?? ""],
  enabled: () => detailOpen.value && detailClass.value !== null,
  query: () =>
    unwrap(
      api.GET("/my/results/{course_class_id}", {
        params: { path: { course_class_id: detailClass.value! } },
      }),
      { 404: "Kết quả của lớp này chưa được công bố." },
    ),
});
const detailFailure = computed(() =>
  detail.error.value ? describeFailure(detail.error.value) : null,
);

function showDetail(item: PublishedResult) {
  detailClass.value = item.course_class_id;
  detailOpen.value = true;
}
</script>

<template>
  <div>
    <PageHeader
      description="Điểm tổng kết được công bố sau khi giảng viên chốt điểm lớp học phần."
      eyebrow="Học tập"
      title="Kết quả học tập"
    />

    <dl class="mb-6 grid gap-4 sm:grid-cols-3">
      <div
        v-for="stat in stats"
        :key="stat.label"
        class="border-line bg-card rounded-2xl border p-5"
      >
        <dt class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
          {{ stat.label }}
        </dt>
        <dd class="text-ink mt-1 text-3xl font-extrabold">{{ stat.value }}</dd>
      </div>
    </dl>

    <DataPanel :icon="ChartNoAxesColumn" :subtitle="`${items.length} học phần`" title="Bảng điểm">
      <template #actions>
        <AppButton
          :loading="results.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="results.refetch()"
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
          label="Tìm học phần hoặc mã lớp"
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
          v-model="result"
          clearable
          hide-details
          :items="choices(COURSE_RESULT)"
          label="Kết quả"
        />
      </div>
      <AppTable
        :empty-icon="ChartNoAxesColumn"
        :empty-description="
          publishedResults.length
            ? 'Thử đổi từ khóa hoặc bỏ bớt bộ lọc.'
            : 'Kết quả xuất hiện khi giảng viên chốt điểm lớp học phần.'
        "
        :empty-title="
          publishedResults.length
            ? 'Không tìm thấy kết quả phù hợp'
            : 'Chưa có kết quả được công bố'
        "
        :failure="failure"
        :headers="headers"
        :items="items"
        :loading="results.isLoading.value"
        @retry="results.refetch()"
      >
        <template #item.course_name="{ item }">
          <div class="py-3">
            <p class="text-ink font-bold">{{ item.course_code }} · {{ item.course_name }}</p>
            <p class="text-ink-mute text-xs">Lớp {{ item.class_code }}</p>
          </div>
        </template>
        <template #item.semester_id="{ item }">{{ semesters.label(item.semester_id) }}</template>
        <template #item.final_score="{ item }"
          ><span class="font-bold">{{ formatNumber(item.final_score) }}</span></template
        >
        <template #item.letter_grade="{ item }"
          ><span class="text-ink font-extrabold">{{ item.letter_grade ?? "—" }}</span></template
        >
        <template #item.result="{ item }">
          <StatusChip :status="item.result ? COURSE_RESULT[item.result] : undefined" />
        </template>
        <template #item.actions="{ item }">
          <AppButton
            :aria-label="`Xem điểm thành phần ${item.course_name}`"
            :icon="Eye"
            size="small"
            @click="showDetail(item)"
            tone="text"
          />
        </template>
      </AppTable>
    </DataPanel>

    <VDialog v-model="detailOpen" aria-label="Điểm thành phần" max-width="560">
      <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
        <VCardTitle class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          {{
            detail.data.value
              ? `${detail.data.value.course_code} · ${detail.data.value.course_name}`
              : "Điểm thành phần"
          }}
        </VCardTitle>
        <VCardText class="text-ink-soft text-sm">
          <AppAlert v-if="detailFailure" type="error">{{ detailFailure }}</AppAlert>
          <template v-else-if="detail.data.value">
            <p class="mb-3">
              Lớp {{ detail.data.value.class_code }} · Giảng viên:
              {{ lecturerNames(detail.data.value.lecturers) }}
            </p>
            <VTable class="border-line rounded-xl border text-left" density="compact">
              <thead
                class="[&_th]:text-ink-mute! [&_th]:text-[11px]! [&_th]:font-extrabold! [&_th]:tracking-[0.1em] [&_th]:uppercase"
              >
                <tr>
                  <th>Thành phần</th>
                  <th class="text-right">Trọng số</th>
                  <th class="text-right">Điểm</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="component in detail.data.value.components" :key="component.component_id">
                  <td class="text-ink font-semibold">{{ component.name }}</td>
                  <td class="text-right">{{ formatNumber(component.weight) }}%</td>
                  <td class="text-ink text-right font-bold">
                    {{ formatNumber(component.score) }}
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr class="bg-canvas">
                  <td class="text-ink font-extrabold" colspan="2">Tổng kết</td>
                  <td class="text-ink text-right font-extrabold">
                    {{ formatNumber(detail.data.value.final_score) }} ·
                    {{ detail.data.value.letter_grade }}
                  </td>
                </tr>
              </tfoot>
            </VTable>
          </template>
          <p v-else>Đang tải…</p>
        </VCardText>
        <VCardActions class="px-6 pb-5">
          <VSpacer />
          <AppButton @click="detailOpen = false" tone="text">Đóng</AppButton>
        </VCardActions>
      </VCard>
    </VDialog>
  </div>
</template>
