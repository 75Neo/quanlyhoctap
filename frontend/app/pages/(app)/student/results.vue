<script setup lang="ts">
import { VTable } from "vuetify/components/VTable";
import { ChartNoAxesColumn, Eye, RefreshCw } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed, ref } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTable from "@/components/ui/AppTable.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useSemesters } from "@/composables/useCatalog";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { formatNumber, lecturerNames } from "@/utils/format";
import { COURSE_RESULT } from "#shared/types/enrollment";
import type { PublishedResult } from "#shared/types/grading";

definePage({ meta: { roles: ["STUDENT"], title: "Kết quả học tập" } });

const semesters = useSemesters();
const semesterId = ref<string | null>(null);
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
        class="rounded-2xl border border-line bg-card p-5"
      >
        <dt class="text-[11px] font-extrabold tracking-[0.12em] text-ink-mute uppercase">
          {{ stat.label }}
        </dt>
        <dd class="mt-1 text-3xl font-extrabold text-ink">{{ stat.value }}</dd>
      </div>
    </dl>

    <DataPanel
      :icon="ChartNoAxesColumn"
      :subtitle="`${results.data.value?.length ?? 0} học phần`"
      title="Bảng điểm"
    >
      <template #actions>
        <AppSelect
          v-model="semesterId"
          class="w-56"
          clearable
          hide-details
          :items="semesters.options.value"
          label="Học kỳ"
        />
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
      <AppTable
        :empty-icon="ChartNoAxesColumn"
        empty-description="Kết quả xuất hiện khi giảng viên chốt điểm lớp học phần."
        empty-title="Chưa có kết quả được công bố"
        :failure="failure"
        :headers="headers"
        :items="results.data.value ?? []"
        :loading="results.isLoading.value"
        @retry="results.refetch()"
      >
        <template #item.course_name="{ item }">
          <div class="py-3">
            <p class="font-bold text-ink">{{ item.course_code }} · {{ item.course_name }}</p>
            <p class="text-xs text-ink-mute">Lớp {{ item.class_code }}</p>
          </div>
        </template>
        <template #item.semester_id="{ item }">{{ semesters.label(item.semester_id) }}</template>
        <template #item.final_score="{ item }"
          ><span class="font-bold">{{ formatNumber(item.final_score) }}</span></template
        >
        <template #item.letter_grade="{ item }"
          ><span class="font-extrabold text-ink">{{ item.letter_grade ?? "—" }}</span></template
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
      <VCard class="rounded-3xl bg-card p-2 sm:p-3" variant="flat">
        <VCardTitle class="pt-5 text-xl font-extrabold tracking-[-0.03em] text-ink">
          {{
            detail.data.value
              ? `${detail.data.value.course_code} · ${detail.data.value.course_name}`
              : "Điểm thành phần"
          }}
        </VCardTitle>
        <VCardText class="text-sm text-ink-soft">
          <AppAlert v-if="detailFailure" type="error">{{ detailFailure }}</AppAlert>
          <template v-else-if="detail.data.value">
            <p class="mb-3">
              Lớp {{ detail.data.value.class_code }} · Giảng viên:
              {{ lecturerNames(detail.data.value.lecturers) }}
            </p>
            <VTable class="rounded-xl border border-line text-left" density="compact">
              <thead
                class="[&_th]:text-[11px]! [&_th]:font-extrabold! [&_th]:tracking-[0.1em] [&_th]:text-ink-mute! [&_th]:uppercase"
              >
                <tr>
                  <th>Thành phần</th>
                  <th class="text-right">Trọng số</th>
                  <th class="text-right">Điểm</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="component in detail.data.value.components" :key="component.component_id">
                  <td class="font-semibold text-ink">{{ component.name }}</td>
                  <td class="text-right">{{ formatNumber(component.weight) }}%</td>
                  <td class="text-right font-bold text-ink">
                    {{ formatNumber(component.score) }}
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr class="bg-canvas">
                  <td class="font-extrabold text-ink" colspan="2">Tổng kết</td>
                  <td class="text-right font-extrabold text-ink">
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
