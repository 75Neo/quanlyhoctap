<script setup lang="ts">
import { computed } from "vue";

import { COURSE_CLASS_STATUS, GRADING_STATUS, type CourseClass } from "#shared/types/scheduling";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses, useSemesters } from "@/composables/useCatalog";
import { formatDateTime } from "@/utils/format";

const props = defineProps<{ courseClass: CourseClass; studentCount?: number }>();

const courses = useCourses();
const semesters = useSemesters();
const course = computed(() => courses.byId.value.get(props.courseClass.course_id));
const facts = computed(() => [
  {
    label: "Học phần",
    value: course.value
      ? `${course.value.code} · ${course.value.name}`
      : courses.label(props.courseClass.course_id),
  },
  { label: "Học kỳ", value: semesters.label(props.courseClass.semester_id) },
  { label: "Tín chỉ", value: course.value ? String(course.value.credits) : "—" },
  {
    label: "Sĩ số",
    value:
      props.studentCount === undefined
        ? `Tối đa ${props.courseClass.capacity}`
        : `${props.studentCount} / ${props.courseClass.capacity}`,
  },
]);
</script>

<template>
  <section class="border-line bg-card mb-6 rounded-3xl border p-5 sm:p-7">
    <div class="flex flex-wrap items-center gap-2">
      <StatusChip :status="COURSE_CLASS_STATUS[courseClass.status]" />
      <StatusChip :status="GRADING_STATUS[courseClass.grading_status]" />
      <span v-if="courseClass.finalized_at" class="text-ink-mute text-xs">
        Chốt điểm lúc {{ formatDateTime(courseClass.finalized_at) }}
      </span>
    </div>
    <dl class="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div v-for="fact in facts" :key="fact.label">
        <dt class="text-ink-mute text-[11px] font-extrabold tracking-[0.12em] uppercase">
          {{ fact.label }}
        </dt>
        <dd class="text-ink mt-1 text-sm font-semibold">{{ fact.value }}</dd>
      </div>
    </dl>
  </section>
</template>
