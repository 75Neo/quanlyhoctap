<script setup lang="ts">
import { ArrowUpRight, BookCopy, RefreshCw, Search } from "@lucide/vue";
import { computed, ref } from "vue";

import {
  COURSE_CLASS_STATUS,
  GRADING_STATUS,
  type CourseClassStatus,
} from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTable from "@/components/ui/AppTable.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses, useSemesters } from "@/composables/useCatalog";
import { useMyClasses } from "@/composables/useMyClasses";
import { choices } from "@/utils/form";
import { foldSearch } from "@/utils/search";

definePage({ meta: { roles: ["LECTURER"], title: "Lớp của tôi" } });

const classes = useMyClasses();
const courses = useCourses();
const semesters = useSemesters();
const semesterId = ref<string | null>(null);
const search = ref<string | null>(null);
const status = ref<CourseClassStatus | null>(null);

const semesterOptions = computed(() => {
  const ids = new Set(classes.items.value.map((item) => item.semester_id));
  return semesters.options.value.filter((option) => ids.has(option.value));
});

const items = computed(() => {
  const term = foldSearch(search.value?.trim() ?? "");
  return classes.items.value.filter((item) => {
    if (semesterId.value && item.semester_id !== semesterId.value) return false;
    if (status.value && item.status !== status.value) return false;

    const course = courses.byId.value.get(item.course_id);
    return (
      !term ||
      foldSearch(`${item.class_code} ${course?.code ?? ""} ${course?.name ?? ""}`).includes(term)
    );
  });
});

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
          :items="semesterOptions"
          label="Học kỳ"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(COURSE_CLASS_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppTable
        :empty-icon="BookCopy"
        :empty-description="
          classes.items.value.length
            ? 'Thử đổi từ khóa hoặc bỏ bớt bộ lọc.'
            : 'Liên hệ giáo vụ nếu bạn cần được phân công giảng dạy.'
        "
        :empty-title="
          classes.items.value.length
            ? 'Không tìm thấy lớp học phần phù hợp'
            : 'Bạn chưa được phân công lớp nào'
        "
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
