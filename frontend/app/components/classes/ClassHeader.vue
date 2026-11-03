<script setup lang="ts">
import { computed } from "vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses, useSemesters } from "@/composables/useCatalog";
import { formatDateTime } from "@/utils/format";
import { COURSE_CLASS_STATUS, GRADING_STATUS, type CourseClass } from "#shared/types/scheduling";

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
  <section class="mb-6 rounded-3xl border border-line bg-card p-5 sm:p-7">
    <div class="flex flex-wrap items-center gap-2">
      <StatusChip :status="COURSE_CLASS_STATUS[courseClass.status]" />
      <StatusChip :status="GRADING_STATUS[courseClass.grading_status]" />
      <span v-if="courseClass.finalized_at" class="text-xs text-ink-mute">
        Chốt điểm lúc {{ formatDateTime(courseClass.finalized_at) }}
      </span>
    </div>
    <dl class="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div v-for="fact in facts" :key="fact.label">
        <dt class="text-[11px] font-extrabold tracking-[0.12em] text-ink-mute uppercase">
          {{ fact.label }}
        </dt>
        <dd class="mt-1 text-sm font-semibold text-ink">{{ fact.value }}</dd>
      </div>
    </dl>
  </section>
</template>
