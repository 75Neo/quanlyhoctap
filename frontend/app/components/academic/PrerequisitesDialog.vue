<script setup lang="ts">
import { Plus, Trash2 } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed, ref, useId, watch } from "vue";
import {
  VCard,
  VCardActions,
  VCardSubtitle,
  VCardText,
  VCardTitle,
} from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VDivider } from "vuetify/components/VDivider";
import { VSpacer } from "vuetify/components/VGrid";
import { VList, VListItem, VListItemTitle } from "vuetify/components/VList";
import { VProgressLinear } from "vuetify/components/VProgressLinear";

import type { Course, CoursePrerequisite } from "#shared/types/academic";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import { useAction } from "@/composables/useAction";
import { useCourses } from "@/composables/useCatalog";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { describeFailure, ensure, unwrap } from "@/utils/api-errors";

const MESSAGES = {
  404: "Không tìm thấy học phần.",
  409: "Học phần này đã là điều kiện tiên quyết hoặc tạo thành vòng lặp.",
  422: "Điểm tối thiểu phải là A, B, C, D hoặc F và không chọn chính học phần này.",
};
const GRADES = ["A", "B", "C", "D", "F"];

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ course: Course | null; canWrite: boolean }>();

const titleId = useId();
useReturnFocus(open);
const courses = useCourses(open);

const query = useQuery({
  key: () => ["courses", props.course?.id ?? "", "prerequisites"],
  enabled: () => open.value && props.course !== null,
  query: () =>
    unwrap(
      api.GET("/courses/{course_id}/prerequisites", {
        params: { path: { course_id: props.course!.id } },
      }),
    ),
});
const items = computed<CoursePrerequisite[]>(() => query.data.value ?? []);
const loadFailure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));

const candidate = ref<string | null>(null);
const grade = ref("D");
const candidates = computed(() => {
  const taken = new Set(items.value.map((item) => item.prerequisite_course_id));
  return courses.options.value.filter(
    (option) => option.value !== props.course?.id && !taken.has(option.value),
  );
});

const action = useAction(async (run: () => Promise<void>) => {
  await run();
  await query.refetch();
});

function add() {
  const course = props.course;
  const prerequisite = candidate.value;
  if (!course || !prerequisite) return;
  void action.run(async () => {
    await ensure(
      api.POST("/courses/{course_id}/prerequisites", {
        params: { path: { course_id: course.id } },
        body: { prerequisite_course_id: prerequisite, minimum_grade: grade.value },
      }),
      MESSAGES,
    );
    candidate.value = null;
  });
}

function update(item: CoursePrerequisite, minimum: string) {
  void action.run(() =>
    ensure(
      api.PATCH("/courses/{course_id}/prerequisites/{prerequisite_id}", {
        params: {
          path: { course_id: item.course_id, prerequisite_id: item.prerequisite_course_id },
        },
        body: { minimum_grade: minimum },
      }),
      MESSAGES,
    ),
  );
}

function remove(item: CoursePrerequisite) {
  void action.run(() =>
    ensure(
      api.DELETE("/courses/{course_id}/prerequisites/{prerequisite_id}", {
        params: {
          path: { course_id: item.course_id, prerequisite_id: item.prerequisite_course_id },
        },
      }),
      MESSAGES,
    ),
  );
}

watch(open, (value) => {
  if (!value) return;
  action.error.value = undefined;
  candidate.value = null;
  grade.value = "D";
});
</script>

<template>
  <VDialog v-model="open" :aria-labelledby="titleId" max-width="640" scrollable>
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VCardTitle :id="titleId" class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
        Học phần tiên quyết
      </VCardTitle>
      <VCardSubtitle class="text-ink-soft text-sm whitespace-normal">
        {{ course ? `${course.code} · ${course.name}` : "" }} — sinh viên phải đạt điểm chữ tối
        thiểu ở các học phần dưới đây trước khi đăng ký.
      </VCardSubtitle>
      <VCardText class="flex flex-col gap-3 pt-5">
        <VProgressLinear
          v-if="query.isLoading.value || action.pending.value"
          color="primary"
          indeterminate
        />
        <AppAlert v-if="action.failure.value" density="comfortable" type="error">
          {{ action.failure.value }}
        </AppAlert>
        <AppAlert v-if="loadFailure" density="comfortable" type="error">{{ loadFailure }}</AppAlert>

        <VList v-if="items.length" class="border-line rounded-2xl border py-0">
          <template v-for="(item, index) in items" :key="item.prerequisite_course_id">
            <VDivider v-if="index > 0" />
            <VListItem class="px-4 py-1">
              <VListItemTitle class="text-ink text-sm font-semibold">
                {{ courses.label(item.prerequisite_course_id) }}
              </VListItemTitle>
              <template #append>
                <div class="flex items-center gap-2">
                  <AppSelect
                    v-if="canWrite"
                    class="w-28"
                    :disabled="action.pending.value"
                    hide-details
                    :items="GRADES"
                    label="Tối thiểu"
                    :model-value="item.minimum_grade"
                    @update:model-value="update(item, $event)"
                  />
                  <span v-else class="text-ink-soft text-sm"
                    >Tối thiểu {{ item.minimum_grade }}</span
                  >
                  <AppButton
                    v-if="canWrite"
                    :aria-label="`Bỏ điều kiện ${courses.label(item.prerequisite_course_id)}`"
                    :disabled="action.pending.value"
                    :icon="Trash2"
                    size="small"
                    @click="remove(item)"
                    tone="danger"
                  />
                </div>
              </template>
            </VListItem>
          </template>
        </VList>
        <p v-else-if="!query.isLoading.value" class="text-ink-mute text-sm">
          Học phần này chưa có điều kiện tiên quyết.
        </p>

        <div v-if="canWrite" class="mt-2 grid items-start gap-3 sm:grid-cols-[1fr_7rem_auto]">
          <AppSelect
            v-model="candidate"
            hide-details
            :items="candidates"
            label="Thêm học phần tiên quyết"
            searchable
          />
          <AppSelect v-model="grade" hide-details :items="GRADES" label="Tối thiểu" />
          <AppButton
            class="h-12"
            :disabled="!candidate"
            :loading="action.pending.value"
            :prepend-icon="Plus"
            @click="add"
            tone="primary"
          >
            Thêm
          </AppButton>
        </div>
      </VCardText>
      <VCardActions class="px-6 pb-5">
        <VSpacer />
        <AppButton @click="open = false" tone="text">Đóng</AppButton>
      </VCardActions>
    </VCard>
  </VDialog>
</template>
