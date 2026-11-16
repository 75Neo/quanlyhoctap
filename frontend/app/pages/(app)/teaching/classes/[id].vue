<script setup lang="ts">
import { CalendarDays, ClipboardCheck, Table2, UsersRound } from "@lucide/vue";
import { computed } from "vue";
import { useRoute } from "vue-router";

import AttendancePanel from "@/components/classes/AttendancePanel.vue";
import ClassHeader from "@/components/classes/ClassHeader.vue";
import ExamsPanel from "@/components/classes/ExamsPanel.vue";
import GradeBoard from "@/components/classes/GradeBoard.vue";
import GradeComponentsPanel from "@/components/classes/GradeComponentsPanel.vue";
import RosterPanel from "@/components/classes/RosterPanel.vue";
import SchedulesPanel from "@/components/classes/SchedulesPanel.vue";
import { useCourseClass } from "@/components/classes/useCourseClass";
import { useRoster } from "@/components/classes/useRoster";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppTabs from "@/components/ui/AppTabs.vue";
import { useQueryTab } from "@/composables/useQueryTab";

definePage({ meta: { roles: ["LECTURER"], title: "Chi tiết lớp" } });

const route = useRoute("/(app)/teaching/classes/[id]");
const id = computed(() => route.params.id);
const courseClass = useCourseClass(id);
const roster = useRoster(id);

const tabs = [
  { value: "students", title: "Sinh viên", icon: UsersRound },
  { value: "attendance", title: "Điểm danh", icon: ClipboardCheck },
  { value: "grades", title: "Nhập điểm", icon: Table2 },
  { value: "schedule", title: "Lịch học và lịch thi", icon: CalendarDays },
];
const tab = useQueryTab(tabs.map((item) => item.value));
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
        description="Danh sách sinh viên, điểm danh từng buổi và nhập điểm cho lớp bạn phụ trách."
        eyebrow="Lớp của tôi"
        :title="`Lớp ${courseClass.data.value.class_code}`"
      />
      <ClassHeader
        :course-class="courseClass.data.value"
        :student-count="roster.items.value.length"
      />
      <AppTabs v-model="tab" :tabs="tabs" />

      <RosterPanel
        v-if="tab === 'students'"
        :class-code="courseClass.data.value.class_code"
        :class-id="id"
      />
      <AttendancePanel v-else-if="tab === 'attendance'" :class-id="id" />
      <div v-else-if="tab === 'grades'" class="grid gap-6">
        <GradeBoard :course-class="courseClass.data.value" editable />
        <GradeComponentsPanel :can-write="false" :class-id="id" />
      </div>
      <div v-else class="grid gap-6">
        <SchedulesPanel :can-write="false" :class-id="id" />
        <ExamsPanel :can-write="false" :class-id="id" />
      </div>
    </template>
  </div>
</template>
