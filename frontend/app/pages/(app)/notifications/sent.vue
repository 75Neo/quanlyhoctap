<script setup lang="ts">
import { Archive, Megaphone, Plus, RefreshCw, Search, Send } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import {
  NOTIFICATION_STATUS,
  NOTIFICATION_TYPE_LABELS,
  SENDABLE_TYPES,
  type Notification,
  type NotificationStatus,
  type NotificationType,
} from "#shared/types/notification";
import DataPanel from "@/components/DataPanel.vue";
import PublishDialog from "@/components/notifications/PublishDialog.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourseClasses } from "@/composables/useCatalog";
import { useCrud } from "@/composables/useCrud";
import { useMyClasses } from "@/composables/useMyClasses";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";
import { formatDateTime } from "@/utils/format";
import { markdownToText } from "@/utils/markdown";

definePage({ meta: { roles: ["ADMIN", "ACADEMIC_AFFAIRS", "LECTURER"], title: "Gửi thông báo" } });

const MESSAGES = {
  403: "Bạn không được gửi loại thông báo này hoặc không phụ trách lớp đã chọn.",
  404: "Không tìm thấy thông báo hoặc lớp học phần.",
  409: "Chỉ sửa hoặc gửi được thông báo ở trạng thái nháp.",
  422: "Nội dung thông báo không hợp lệ.",
};

const { session, isLecturer } = useRole();
const types = computed<NotificationType[]>(() =>
  session.role ? (SENDABLE_TYPES[session.role] ?? []) : [],
);
const myClasses = useMyClasses();
const classes = useCourseClasses(() => !isLecturer.value);
const classLabel = (id: string | null) =>
  id ? (myClasses.items.value.find((item) => item.id === id)?.class_code ?? classes.label(id)) : "";

const search = ref<string | null>("");
const term = refDebounced(
  computed(() => search.value?.trim() || undefined),
  350,
);
const status = ref<NotificationStatus | null>(null);
const hasFilters = computed(() => Boolean(term.value || status.value));
const list = usePagedList({
  key: ["notifications", "sent"],
  filters: () => ({
    search: term.value,
    status: status.value ?? undefined,
  }),
  load: (query) => unwrap(api.GET("/notifications/sent", { params: { query } })),
});

const headers = [
  { title: "Thông báo", key: "title" },
  { title: "Loại", key: "type" },
  { title: "Trạng thái", key: "status" },
  { title: "Cập nhật", key: "updated_at" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields = computed<FormField[]>(() => [
  {
    key: "type",
    label: "Loại thông báo",
    type: "select",
    items: types.value.map((type) => ({ title: NOTIFICATION_TYPE_LABELS[type], value: type })),
    default: types.value[0],
    onEdit: false,
  },
  ...(isLecturer.value
    ? [
        {
          key: "course_class_id",
          label: "Lớp học phần",
          type: "select",
          items: myClasses.items.value
            .filter((item) => item.status !== "CANCELLED")
            .map((item) => ({ title: item.class_code, value: item.id })),
          onEdit: false,
        } satisfies FormField,
      ]
    : []),
  { key: "title", label: "Tiêu đề", maxLength: 200, wide: true },
  { key: "content", label: "Nội dung", type: "markdown", maxLength: 5000 },
]);

const crud = useCrud<Notification>(["notifications"]);
const publishOpen = ref(false);
const publishing = ref<Notification | null>(null);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/notifications/{notification_id}", {
        params: { path: { notification_id: crud.editing.value.id } },
        body: {
          title: changes.title as string | undefined,
          content: changes.content as string | undefined,
        },
      }),
      MESSAGES,
    );
    return "Đã lưu bản nháp.";
  }
  await ensure(
    api.POST("/notifications", {
      body: {
        type: values.type as NotificationType,
        title: String(values.title),
        content: String(values.content),
        course_class_id: (values.course_class_id as string | undefined) ?? null,
      },
    }),
    MESSAGES,
  );
  return "Đã tạo bản nháp. Bấm Gửi để phát hành.";
}

function publish(item: Notification) {
  publishing.value = item;
  publishOpen.value = true;
}

function archive(item: Notification) {
  crud.remove({
    title: item.status === "DRAFT" ? "Xoá bản nháp" : "Thu hồi thông báo",
    message:
      item.status === "DRAFT"
        ? `Xoá bản nháp "${item.title}"?`
        : `Thu hồi "${item.title}"? Người nhận sẽ không còn thấy thông báo này.`,
    confirmLabel: item.status === "DRAFT" ? "Xoá" : "Thu hồi",
    done: item.status === "DRAFT" ? "Đã xoá bản nháp." : "Đã thu hồi thông báo.",
    action: () =>
      ensure(
        api.DELETE("/notifications/{notification_id}", {
          params: { path: { notification_id: item.id } },
        }),
        MESSAGES,
      ),
  });
}
</script>

<template>
  <div>
    <PageHeader
      :description="
        isLecturer
          ? 'Soạn và gửi thông báo cho sinh viên các lớp bạn phụ trách.'
          : 'Soạn thông báo, gửi cho toàn bộ người dùng phù hợp hoặc một nhóm người nhận chọn sẵn.'
      "
      eyebrow="Thông báo"
      title="Gửi thông báo"
    >
      <template #actions>
        <AppButton
          :disabled="!types.length"
          :prepend-icon="Plus"
          size="large"
          @click="crud.create()"
          tone="primary"
        >
          Soạn thông báo
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="Megaphone"
      :subtitle="`${list.total.value} thông báo`"
      title="Thông báo đã soạn"
    >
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
      <div
        class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-[minmax(0,24rem)_14rem] sm:px-7"
      >
        <AppTextField
          v-model="search"
          clearable
          hide-details
          label="Tìm theo tiêu đề hoặc nội dung"
          maxlength="200"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(NOTIFICATION_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-description="hasFilters ? 'Thử đổi từ khóa hoặc bộ lọc.' : undefined"
        :empty-icon="Megaphone"
        :empty-title="
          hasFilters ? 'Không tìm thấy thông báo phù hợp' : 'Bạn chưa soạn thông báo nào'
        "
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.title="{ item }">
          <div class="max-w-xl py-3">
            <RouterLink
              class="text-ink hover:text-brand-700 font-bold no-underline hover:underline"
              :to="`/notifications/${item.id}`"
            >
              {{ item.title }}
            </RouterLink>
            <p class="text-ink-mute line-clamp-1 text-xs">{{ markdownToText(item.content) }}</p>
          </div>
        </template>
        <template #item.type="{ item }">
          {{ NOTIFICATION_TYPE_LABELS[item.type]
          }}<template v-if="item.course_class_id">
            · {{ classLabel(item.course_class_id) }}</template
          >
        </template>
        <template #item.status="{ item }">
          <StatusChip :status="NOTIFICATION_STATUS[item.status]" />
          <p v-if="item.published_at" class="text-ink-mute mt-1 text-[11px]">
            Gửi {{ formatDateTime(item.published_at) }}
          </p>
        </template>
        <template #item.updated_at="{ item }"
          ><span class="whitespace-nowrap">{{ formatDateTime(item.updated_at) }}</span></template
        >
        <template #item.actions="{ item }">
          <RowActions
            v-if="item.status !== 'ARCHIVED'"
            :edit="item.status === 'DRAFT'"
            :name="item.title"
            :remove="false"
            @edit="crud.edit(item)"
          >
            <AppButton
              v-if="item.status === 'DRAFT'"
              :aria-label="`Gửi ${item.title}`"
              :icon="Send"
              size="small"
              @click="publish(item)"
              tone="text"
            />
            <AppButton
              :aria-label="
                item.status === 'DRAFT' ? `Xoá bản nháp ${item.title}` : `Thu hồi ${item.title}`
              "
              :icon="Archive"
              size="small"
              @click="archive(item)"
              tone="danger"
            />
          </RowActions>
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa bản nháp"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Soạn thông báo"
      :width="760"
      @saved="crud.refresh"
    />
    <PublishDialog v-model="publishOpen" :notification="publishing" @published="crud.refresh" />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
