<script setup lang="ts">
import { ArrowUpRight } from "@lucide/vue";
import { useQuery } from "@pinia/colada";
import { computed } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";

import { LECTURER_STATUS, STUDENT_STATUS } from "#shared/types/people";
import { ROLE_LABELS } from "#shared/types/role";
import { USER_STATUS } from "#shared/types/user";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCurriculums } from "@/composables/useCatalog";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { ApiError, describeFailure, unwrap } from "@/utils/api-errors";
import { formatDate, formatDateTime } from "@/utils/format";

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ userId: string | null }>();

useReturnFocus(open);
const curriculums = useCurriculums(open);

const user = useQuery({
  key: () => ["admin", "users", "detail", props.userId ?? ""],
  enabled: () => open.value && props.userId !== null,
  query: () =>
    unwrap(api.GET("/auth/users/{user_id}", { params: { path: { user_id: props.userId! } } }), {
      404: "Không tìm thấy tài khoản.",
    }),
});

async function optional<T>(load: Promise<T>): Promise<T | null> {
  try {
    return await load;
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
}

const role = computed(() => user.data.value?.role);
const student = useQuery({
  key: () => ["students", props.userId ?? ""],
  enabled: () => open.value && role.value === "STUDENT",
  query: () =>
    optional(
      unwrap(api.GET("/students/{user_id}", { params: { path: { user_id: props.userId! } } })),
    ),
});
const lecturer = useQuery({
  key: () => ["lecturers", props.userId ?? ""],
  enabled: () => open.value && role.value === "LECTURER",
  query: () =>
    optional(
      unwrap(api.GET("/lecturers/{user_id}", { params: { path: { user_id: props.userId! } } })),
    ),
});

const failure = computed(() => {
  const error = user.error.value ?? student.error.value ?? lecturer.error.value;
  return error ? describeFailure(error) : null;
});
const hasProfile = computed(() => role.value === "STUDENT" || role.value === "LECTURER");
const profileLoaded = computed(() =>
  role.value === "STUDENT" ? student.data.value !== undefined : lecturer.data.value !== undefined,
);
</script>

<template>
  <VDialog v-model="open" aria-label="Chi tiết tài khoản" max-width="560">
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VCardTitle class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
        {{ user.data.value?.full_name ?? "Chi tiết tài khoản" }}
      </VCardTitle>
      <VCardText class="text-ink-soft flex flex-col gap-5 text-sm">
        <AppAlert v-if="failure" type="error">{{ failure }}</AppAlert>
        <dl v-if="user.data.value" class="grid grid-cols-[8rem_1fr] gap-x-4 gap-y-2">
          <dt class="text-ink font-bold">Email</dt>
          <dd class="break-all">{{ user.data.value.email }}</dd>
          <dt class="text-ink font-bold">Vai trò</dt>
          <dd>{{ ROLE_LABELS[user.data.value.role] }}</dd>
          <dt class="text-ink font-bold">Trạng thái</dt>
          <dd><StatusChip :status="USER_STATUS[user.data.value.status]" /></dd>
          <dt class="text-ink font-bold">Tạo lúc</dt>
          <dd>{{ formatDateTime(user.data.value.created_at) }}</dd>
          <dt class="text-ink font-bold">Cập nhật</dt>
          <dd>{{ formatDateTime(user.data.value.updated_at) }}</dd>
        </dl>

        <section v-if="hasProfile && profileLoaded" class="border-line rounded-2xl border p-4">
          <p class="text-ink-mute mb-3 text-xs font-extrabold tracking-[0.12em] uppercase">
            Hồ sơ {{ role === "STUDENT" ? "sinh viên" : "giảng viên" }}
          </p>
          <dl v-if="student.data.value" class="grid grid-cols-[8rem_1fr] gap-x-4 gap-y-2">
            <dt class="text-ink font-bold">Mã sinh viên</dt>
            <dd>{{ student.data.value.student_code }}</dd>
            <dt class="text-ink font-bold">Chương trình</dt>
            <dd>{{ curriculums.label(student.data.value.curriculum_id) }}</dd>
            <dt class="text-ink font-bold">Nhập học</dt>
            <dd>{{ formatDate(student.data.value.enrollment_date) }}</dd>
            <dt class="text-ink font-bold">Tình trạng</dt>
            <dd><StatusChip :status="STUDENT_STATUS[student.data.value.student_status]" /></dd>
          </dl>
          <dl v-else-if="lecturer.data.value" class="grid grid-cols-[8rem_1fr] gap-x-4 gap-y-2">
            <dt class="text-ink font-bold">Mã giảng viên</dt>
            <dd>{{ lecturer.data.value.lecturer_code }}</dd>
            <dt class="text-ink font-bold">Học hàm, học vị</dt>
            <dd>{{ lecturer.data.value.academic_title || "—" }}</dd>
            <dt class="text-ink font-bold">Tình trạng</dt>
            <dd><StatusChip :status="LECTURER_STATUS[lecturer.data.value.lecturer_status]" /></dd>
          </dl>
          <p v-else>Tài khoản này chưa có hồ sơ.</p>
          <AppButton
            :append-icon="ArrowUpRight"
            class="mt-3"
            size="small"
            :to="role === 'STUDENT' ? '/people/students' : '/people/lecturers'"
            tone="tonal"
          >
            {{ student.data.value || lecturer.data.value ? "Quản lý hồ sơ" : "Tạo hồ sơ" }}
          </AppButton>
        </section>
      </VCardText>
      <VCardActions class="px-6 pb-5">
        <VSpacer />
        <AppButton @click="open = false" tone="text">Đóng</AppButton>
      </VCardActions>
    </VCard>
  </VDialog>
</template>
