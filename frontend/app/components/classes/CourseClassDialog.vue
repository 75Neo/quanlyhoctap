<script setup lang="ts">
import { Plus, Trash2 } from "@lucide/vue";
import { computed, reactive, ref, watch } from "vue";

import type { components } from "#shared/types/api";
import {
  COURSE_CLASS_STATUS,
  DAYS_OF_WEEK,
  type CourseClass,
  type CourseClassStatus,
} from "#shared/types/scheduling";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import FormDialog from "@/components/ui/FormDialog.vue";
import { useAction } from "@/composables/useAction";
import { useCourses, useLessonPeriods, useRooms, useSemesters } from "@/composables/useCatalog";
import { api } from "@/utils/api";
import { ensure } from "@/utils/api-errors";
import { choices, rulesFor } from "@/utils/form";

type Schemas = components["schemas"];
type ScheduleRow = {
  room_id: string | null;
  day_of_week: number | null;
  start_period_no: number | null;
  end_period_no: number | null;
  start_date: string;
  end_date: string;
};

const MESSAGES = {
  404: "Không tìm thấy học phần, học kỳ hoặc phòng học.",
  409: "Mã lớp đã tồn tại trong học kỳ hoặc lịch học bị trùng phòng.",
  422: "Thông tin lớp hoặc lịch học không hợp lệ (tiết kết thúc phải sau tiết bắt đầu, thời gian nằm trong học kỳ).",
};

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ courseClass: CourseClass | null }>();
const emit = defineEmits<{ saved: [message: string] }>();

const courses = useCourses(open);
const semesters = useSemesters(open);
const rooms = useRooms(open);
const periods = useLessonPeriods(open);

const isEdit = computed(() => props.courseClass !== null);
const form = reactive({
  course_id: null as string | null,
  semester_id: null as string | null,
  class_code: "",
  capacity: "60",
  status: "DRAFT" as CourseClassStatus,
});
const schedules = ref<ScheduleRow[]>([]);

const required = (label: string) => rulesFor({ key: label, label });
const capacityRules = rulesFor({
  key: "capacity",
  label: "Sĩ số tối đa",
  type: "number",
  min: 1,
  max: 1000,
});
const dayOptions = Object.entries(DAYS_OF_WEEK).map(([value, title]) => ({
  title,
  value: Number(value),
}));

function addSchedule() {
  const semester = semesters.byId.value.get(form.semester_id ?? "");
  schedules.value.push({
    room_id: null,
    day_of_week: null,
    start_period_no: null,
    end_period_no: null,
    start_date: semester?.start_date ?? "",
    end_date: semester?.end_date ?? "",
  });
}

const save = useAction(async () => {
  const current = props.courseClass;
  if (current) {
    const body: Schemas["UpdateCourseClassBody"] = {};
    if (form.course_id !== current.course_id) body.course_id = form.course_id;
    if (form.semester_id !== current.semester_id) body.semester_id = form.semester_id;
    if (form.class_code.trim() !== current.class_code) body.class_code = form.class_code.trim();
    if (Number(form.capacity) !== current.capacity) body.capacity = Number(form.capacity);
    if (form.status !== current.status) body.status = form.status;
    if (Object.keys(body).length) {
      await ensure(
        api.PATCH("/course-classes/{id}", { params: { path: { id: current.id } }, body }),
        MESSAGES,
      );
      emit("saved", "Đã cập nhật lớp học phần.");
    }
  } else {
    await ensure(
      api.POST("/course-classes", {
        body: {
          course_id: form.course_id!,
          semester_id: form.semester_id!,
          class_code: form.class_code.trim(),
          capacity: Number(form.capacity),
          status: form.status,
          schedules: schedules.value.map((row) => ({
            room_id: row.room_id!,
            day_of_week: row.day_of_week!,
            start_period_no: row.start_period_no!,
            end_period_no: row.end_period_no!,
            start_date: row.start_date,
            end_date: row.end_date,
          })),
        },
      }),
      MESSAGES,
    );
    emit("saved", "Đã mở lớp học phần.");
  }
  open.value = false;
});

watch(open, (value) => {
  if (!value) return;
  save.error.value = undefined;
  const current = props.courseClass;
  form.course_id = current?.course_id ?? null;
  form.semester_id = current?.semester_id ?? null;
  form.class_code = current?.class_code ?? "";
  form.capacity = String(current?.capacity ?? 60);
  form.status = current?.status ?? "DRAFT";
  schedules.value = [];
});
</script>

<template>
  <FormDialog
    v-model="open"
    :description="
      isEdit
        ? 'Lịch học được điều chỉnh trong trang chi tiết lớp.'
        : 'Có thể thiết lập lịch học hằng tuần ngay khi mở lớp.'
    "
    :failure="save.failure.value"
    :pending="save.pending.value"
    :submit-label="isEdit ? 'Lưu thay đổi' : 'Mở lớp'"
    :title="isEdit ? 'Sửa lớp học phần' : 'Mở lớp học phần'"
    :width="760"
    @submit="save.run()"
  >
    <div class="grid gap-x-4 sm:grid-cols-2">
      <AppSelect
        v-model="form.course_id"
        class="sm:col-span-2"
        :items="courses.options.value"
        label="Học phần"
        :rules="required('Học phần')"
        searchable
      />
      <AppSelect
        v-model="form.semester_id"
        :items="semesters.options.value"
        label="Học kỳ"
        :rules="required('Học kỳ')"
        searchable
      />
      <AppTextField
        v-model="form.class_code"
        label="Mã lớp"
        maxlength="30"
        :rules="required('Mã lớp')"
      />
      <AppTextField
        v-model="form.capacity"
        label="Sĩ số tối đa"
        :rules="capacityRules"
        type="number"
      />
      <AppSelect v-model="form.status" :items="choices(COURSE_CLASS_STATUS)" label="Trạng thái" />
    </div>

    <template v-if="!isEdit">
      <div class="mt-2 mb-3 flex items-center justify-between gap-3">
        <p class="text-ink text-sm font-extrabold">Lịch học hằng tuần</p>
        <AppButton :prepend-icon="Plus" size="small" @click="addSchedule" tone="tonal"
          >Thêm buổi</AppButton
        >
      </div>
      <p v-if="!schedules.length" class="text-ink-mute mb-2 text-xs">
        Chưa có lịch học. Có thể thêm sau trong trang chi tiết lớp.
      </p>
      <fieldset
        v-for="(row, index) in schedules"
        :key="index"
        class="border-line mb-3 grid gap-x-3 rounded-2xl border p-3 pt-4 sm:grid-cols-3"
      >
        <legend class="text-ink-soft px-2 text-xs font-bold">Buổi {{ index + 1 }}</legend>
        <AppSelect
          v-model="row.day_of_week"
          :items="dayOptions"
          label="Thứ"
          :rules="required('Thứ')"
        />
        <AppSelect
          v-model="row.start_period_no"
          :items="periods.options.value"
          label="Từ tiết"
          :rules="required('Tiết bắt đầu')"
        />
        <AppSelect
          v-model="row.end_period_no"
          :items="periods.options.value"
          label="Đến tiết"
          :rules="required('Tiết kết thúc')"
        />
        <AppSelect
          v-model="row.room_id"
          :items="rooms.options.value"
          label="Phòng"
          :rules="required('Phòng')"
          searchable
        />
        <AppTextField
          v-model="row.start_date"
          label="Từ ngày"
          :rules="required('Ngày bắt đầu')"
          type="date"
        />
        <div class="flex items-start gap-1">
          <AppTextField
            v-model="row.end_date"
            class="flex-1"
            label="Đến ngày"
            :rules="required('Ngày kết thúc')"
            type="date"
          />
          <AppButton
            :aria-label="`Bỏ buổi ${index + 1}`"
            class="mt-1"
            :icon="Trash2"
            size="small"
            @click="schedules.splice(index, 1)"
            tone="danger"
          />
        </div>
      </fieldset>
    </template>
  </FormDialog>
</template>
