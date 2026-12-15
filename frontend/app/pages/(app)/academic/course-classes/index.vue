<script setup lang="ts">
import { ArrowUpRight, Plus, RefreshCw, School, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { ref } from "vue";

import {
  COURSE_CLASS_STATUS,
  GRADING_STATUS,
  type CourseClass,
  type CourseClassStatus,
} from "#shared/types/scheduling";
import CourseClassDialog from "@/components/classes/CourseClassDialog.vue";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourses, useSemesters } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices } from "@/utils/form";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Lớp học phần" } });

const MESSAGES = {
  404: "Không tìm thấy lớp học phần.",
  409: "Lớp đã có sinh viên đăng ký, lịch học hoặc điểm nên không xoá được. Hãy chuyển trạng thái sang Đã huỷ.",
};

const { isAffairs } = useRole();
const courses = useCourses();
const semesters = useSemesters();
const semesterId = ref<string | null>(null);
const courseId = ref<string | null>(null);
const status = ref<CourseClassStatus | null>(null);
const search = ref<string | null>("");
const term = refDebounced(search, 350);

const list = usePagedList({
  key: ["course-classes"],
  filters: () => ({
    semester_id: semesterId.value ?? undefined,
    course_id: courseId.value ?? undefined,
    status: status.value ?? undefined,
    search: term.value?.trim() || undefined,
  }),
  load: (query) => unwrap(api.GET("/course-classes", { params: { query } })),
});

const headers = [
  { title: "Lớp", key: "class_code" },
  { title: "Học kỳ", key: "semester_id" },
  { title: "Sĩ số tối đa", key: "capacity", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "Điểm", key: "grading_status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const crud = useCrud<CourseClass>(["course-classes"]);

function remove(item: CourseClass) {
  crud.remove({
    title: "Xoá lớp học phần",
    message: `Xoá lớp ${item.class_code}? Chỉ xoá được lớp chưa có dữ liệu; nếu lớp đã hoạt động, hãy huỷ lớp bằng cách đổi trạng thái.`,
    done: "Đã xoá lớp học phần.",
    action: () =>
      ensure(api.DELETE("/course-classes/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Mở lớp, phân công giảng viên, xếp lịch học, lịch thi và theo dõi sinh viên của từng lớp."
      eyebrow="Tổ chức giảng dạy"
      title="Lớp học phần"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Mở lớp học phần
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel :icon="School" :subtitle="`${list.total.value} lớp học phần`" title="Danh sách lớp">
      <template #actions>
        <AppButton
          :loading="list.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="list.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>

      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7 lg:grid-cols-4">
        <AppTextField
          v-model="search"
          clearable
          hide-details
          label="Tìm mã lớp, mã hoặc tên học phần"
          :maxlength="100"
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
          v-model="courseId"
          clearable
          hide-details
          :items="courses.options.value"
          label="Học phần"
          searchable
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(COURSE_CLASS_STATUS)"
          label="Trạng thái"
        />
      </div>

      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="School"
        empty-title="Không có lớp học phần phù hợp"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.class_code="{ item }">
          <RouterLink
            class="text-ink block py-3 no-underline hover:underline"
            :to="`/academic/course-classes/${item.id}`"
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
          <RowActions
            :edit="isAffairs"
            :name="`lớp ${item.class_code}`"
            :remove="isAffairs"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          >
            <AppButton
              :aria-label="`Mở chi tiết lớp ${item.class_code}`"
              :icon="ArrowUpRight"
              size="small"
              :to="`/academic/course-classes/${item.id}`"
              tone="text"
            />
          </RowActions>
        </template>
      </AppDataTable>
    </DataPanel>

    <CourseClassDialog
      v-model="crud.formOpen.value"
      :course-class="crud.editing.value"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
