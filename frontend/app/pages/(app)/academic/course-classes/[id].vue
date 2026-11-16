<script setup lang="ts">
import { CalendarDays, Pencil, Presentation, Table2, UsersRound } from "@lucide/vue";
import { computed, ref } from "vue";
import { useRoute } from "vue-router";

import AssignmentsPanel from "@/components/classes/AssignmentsPanel.vue";
import ClassHeader from "@/components/classes/ClassHeader.vue";
import CourseClassDialog from "@/components/classes/CourseClassDialog.vue";
import ExamsPanel from "@/components/classes/ExamsPanel.vue";
import GradeBoard from "@/components/classes/GradeBoard.vue";
import GradeComponentsPanel from "@/components/classes/GradeComponentsPanel.vue";
import RosterPanel from "@/components/classes/RosterPanel.vue";
import SchedulesPanel from "@/components/classes/SchedulesPanel.vue";
import SessionsPanel from "@/components/classes/SessionsPanel.vue";
import { useCourseClass } from "@/components/classes/useCourseClass";
import { useRoster } from "@/components/classes/useRoster";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppTabs from "@/components/ui/AppTabs.vue";
import { useSemesters } from "@/composables/useCatalog";
import { useQueryTab } from "@/composables/useQueryTab";
import { useRefresh } from "@/composables/useRefresh";
import { useRole } from "@/composables/useRole";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Chi tiết lớp học phần" } });

const route = useRoute("/(app)/academic/course-classes/[id]");
const id = computed(() => route.params.id);
const { isAffairs } = useRole();
const courseClass = useCourseClass(id);
const roster = useRoster(id);
const semesters = useSemesters();
const semester = computed(() =>
  semesters.byId.value.get(courseClass.data.value?.semester_id ?? ""),
);
const dates = computed(() =>
  semester.value ? { start: semester.value.start_date, end: semester.value.end_date } : undefined,
);

const tabs = [
  { value: "schedule", title: "Lịch học và lịch thi", icon: CalendarDays },
  { value: "lecturers", title: "Giảng viên", icon: Presentation },
  { value: "students", title: "Sinh viên", icon: UsersRound },
  { value: "grades", title: "Điểm", icon: Table2 },
];
const tab = useQueryTab(tabs.map((item) => item.value));
const editOpen = ref(false);
const refresh = useRefresh(["course-classes"]);
</script>

<template>
  <div>
    <ErrorState
      v-if="courseClass.failure.value"
      :title="courseClass.failure.value"
      @retry="courseClass.refetch()"
    />
    <template v-else-if="courseClass.data.value">
      <PageHeader
        description="Phân công giảng viên, xếp lịch, quản lý sinh viên và thành phần điểm của lớp."
        eyebrow="Lớp học phần"
        :title="`Lớp ${courseClass.data.value.class_code}`"
      >
        <template v-if="isAffairs" #actions>
          <AppButton :prepend-icon="Pencil" size="large" @click="editOpen = true" tone="tonal"
            >Sửa lớp</AppButton
          >
        </template>
      </PageHeader>

      <ClassHeader
        :course-class="courseClass.data.value"
        :student-count="roster.items.value.length"
      />
      <AppTabs v-model="tab" :tabs="tabs" />

      <div v-if="tab === 'schedule'" class="grid gap-6">
        <SchedulesPanel :can-write="isAffairs" :class-id="id" :default-dates="dates" />
        <SessionsPanel :can-write="isAffairs" :class-id="id" />
        <ExamsPanel :can-write="isAffairs" :class-id="id" />
      </div>
      <AssignmentsPanel v-else-if="tab === 'lecturers'" :can-write="isAffairs" :class-id="id" />
      <RosterPanel
        v-else-if="tab === 'students'"
        :can-enroll="isAffairs"
        :class-code="courseClass.data.value.class_code"
        :class-id="id"
        :semester-id="courseClass.data.value.semester_id"
      />
      <div v-else class="grid gap-6">
        <GradeComponentsPanel
          :can-write="isAffairs && courseClass.data.value.grading_status !== 'FINALIZED'"
          :class-id="id"
        />
        <GradeBoard :course-class="courseClass.data.value" :editable="false" />
      </div>

      <CourseClassDialog
        v-model="editOpen"
        :course-class="courseClass.data.value"
        @saved="refresh"
      />
    </template>
  </div>
</template>
