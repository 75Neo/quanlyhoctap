<script setup lang="ts">
import { Circle, CircleDot } from "@lucide/vue";
import { computed, ref, watch } from "vue";
import { VRadio } from "vuetify/components/VRadio";
import { VRadioGroup } from "vuetify/components/VRadioGroup";

import { NOTIFICATION_TYPE_LABELS, type Notification } from "#shared/types/notification";
import AppSelect from "@/components/ui/AppSelect.vue";
import FormDialog from "@/components/ui/FormDialog.vue";
import { useAction } from "@/composables/useAction";
import { useLecturers, useStudents, useUsers } from "@/composables/useCatalog";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure } from "@/utils/api-errors";

const MESSAGES = {
  403: "Bạn không được gửi loại thông báo này.",
  409: "Chỉ gửi được thông báo ở trạng thái nháp.",
  422: "Không có người nhận hợp lệ (người nhận phải là tài khoản đang hoạt động, không phải bạn).",
};

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ notification: Notification | null }>();
const emit = defineEmits<{ published: [message: string] }>();

const { session, isAdmin, isAffairs } = useRole();
const isClass = computed(() => props.notification?.type === "CLASS");
const canPick = computed(() => !isClass.value && (isAdmin.value || isAffairs.value));
const users = useUsers(() => open.value && isAdmin.value);
const students = useStudents(() => open.value && isAffairs.value);
const lecturers = useLecturers(() => open.value && isAffairs.value);

const audience = ref<"all" | "selected">("all");
const recipients = ref<string[]>([]);
const options = computed(() => {
  if (isAdmin.value) {
    return users.items.value
      .filter((user) => user.status === "ACTIVE" && user.id !== session.user?.id)
      .map((user) => ({ title: `${user.full_name} · ${user.email}`, value: user.id }));
  }
  return [
    ...students.items.value.map((item) => ({
      title: `Sinh viên ${item.student_code}`,
      value: item.user_id,
    })),
    ...lecturers.items.value.map((item) => ({
      title: `Giảng viên ${lecturers.label(item.user_id)}`,
      value: item.user_id,
    })),
  ];
});

const rules = [
  (value: unknown) =>
    audience.value === "all" ||
    (Array.isArray(value) && value.length > 0) ||
    "Chọn ít nhất một người nhận.",
];

const description = computed(() => {
  const item = props.notification;
  if (!item) return "";
  if (item.type === "CLASS") return "Thông báo lớp được gửi tới mọi sinh viên đang học lớp này.";
  return `Thông báo ${NOTIFICATION_TYPE_LABELS[item.type].toLowerCase()} được gửi tới các tài khoản đang hoạt động.`;
});

const publish = useAction(async () => {
  const item = props.notification;
  if (!item) return;
  await ensure(
    api.POST("/notifications/{notification_id}/publish", {
      params: { path: { notification_id: item.id } },
      body: {
        recipient_ids: canPick.value && audience.value === "selected" ? recipients.value : null,
      },
    }),
    MESSAGES,
  );
  emit("published", "Đã gửi thông báo.");
  open.value = false;
});

watch(open, (value) => {
  if (!value) return;
  publish.error.value = undefined;
  audience.value = "all";
  recipients.value = [];
});
</script>

<template>
  <FormDialog
    v-model="open"
    :description="description"
    :failure="publish.failure.value"
    :pending="publish.pending.value"
    submit-label="Gửi thông báo"
    :title="notification ? `Gửi “${notification.title}”` : 'Gửi thông báo'"
    @submit="publish.run()"
  >
    <template v-if="canPick">
      <VRadioGroup v-model="audience" color="primary" hide-details>
        <VRadio
          :false-icon="Circle"
          label="Tất cả người dùng đang hoạt động"
          :true-icon="CircleDot"
          value="all"
        />
        <VRadio
          :false-icon="Circle"
          label="Chọn người nhận cụ thể"
          :true-icon="CircleDot"
          value="selected"
        />
      </VRadioGroup>
      <AppSelect
        v-if="audience === 'selected'"
        v-model="recipients"
        chips
        class="mt-3"
        :items="options"
        label="Người nhận"
        multiple
        :rules="rules"
        searchable
      />
    </template>
    <p v-else class="text-ink-soft text-sm">
      Sau khi gửi, thông báo không thể chỉnh sửa; bạn vẫn có thể thu hồi.
    </p>
  </FormDialog>
</template>
