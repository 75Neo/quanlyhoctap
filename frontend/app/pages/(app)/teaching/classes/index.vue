<script setup lang="ts">
import { ArrowUpRight, BookCopy, RefreshCw } from "@lucide/vue";
import { computed, ref } from "vue";

import { COURSE_CLASS_STATUS, GRADING_STATUS } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTable from "@/components/ui/AppTable.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses, useSemesters } from "@/composables/useCatalog";
import { useMyClasses } from "@/composables/useMyClasses";

definePage({ meta: { roles: ["LECTURER"], title: "Lớp của tôi" } });

const classes = useMyClasses();
const courses = useCourses();
const semesters = useSemesters();
const semesterId = ref<string | null>(null);

const semesterOptions = computed(() => {
  const ids = new Set(classes.items.value.map((item) => item.semester_id));
  return semesters.options.value.filter((option) => ids.has(option.value));
});
const items = computed(() =>
  classes.items.value.filter((item) => !semesterId.value || item.semester_id === semesterId.value),
);

const headers = [
  { title: "Lớp", key: "class_code" },
  { title: "Học kỳ", key: "semester_id" },
  { title: "Sĩ số tối đa", key: "capacity", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "Điểm", key: "grading_status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];
</script>

<template>
  <div>
    <PageHeader
      description="Các lớp học phần bạn được phân công: danh sách sinh viên, điểm danh và nhập điểm."
      eyebrow="Giảng dạy"
      title="Lớp của tôi"
    />
    <DataPanel :icon="BookCopy" :subtitle="`${items.length} lớp`" title="Lớp được phân công">
      <template #actions>
        <AppSelect
          v-model="semesterId"
          class="w-56"
          clearable
          hide-details
          :items="semesterOptions"
          label="Học kỳ"
        />
        <AppButton
          :loading="classes.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="classes.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <AppTable
        :empty-icon="BookCopy"
        empty-description="Liên hệ giáo vụ nếu bạn cần được phân công giảng dạy."
        empty-title="Bạn chưa được phân công lớp nào"
        :failure="classes.failure.value"
        :headers="headers"
        :items="items"
        :loading="classes.isLoading.value"
        @retry="classes.refetch()"
      >
        <template #item.class_code="{ item }">
          <RouterLink
            class="text-ink block py-3 no-underline hover:underline"
            :to="`/teaching/classes/${item.id}`"
          >
            <p class="text-ink font-bold">{{ item.class_code }}</p>
            <p class="text-ink-mute text-xs">{{ courses.label(item.course_id) }}</p>
          </RouterLink>
        </template>
        <template #item.semester_id="{ item }">{{ semesters.label(item.semester_id) }}</template>
        <template #item.status="{ item }"
          ><StatusChip :status="COURSE_CLASS_STATUS[item.status]"
        /></template>
        <template #item.grading_status="{ item }"
          ><StatusChip :status="GRADING_STATUS[item.grading_status]"
        /></template>
        <template #item.actions="{ item }">
          <AppButton
            :aria-label="`Mở lớp ${item.class_code}`"
            :icon="ArrowUpRight"
            size="small"
            :to="`/teaching/classes/${item.id}`"
            tone="text"
          />
        </template>
      </AppTable>
    </DataPanel>
  </div>
</template>
