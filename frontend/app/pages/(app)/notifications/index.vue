<script setup lang="ts">
import { Bell, CheckCheck, ChevronLeft, ChevronRight, Inbox, RefreshCw, Search } from "@lucide/vue";
import { useQueryCache } from "@pinia/colada";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";
import { VBtn } from "vuetify/components/VBtn";
import { VBtnToggle } from "vuetify/components/VBtnToggle";
import { VCard } from "vuetify/components/VCard";
import { VChip } from "vuetify/components/VChip";
import { VDivider } from "vuetify/components/VDivider";
import {
  VList,
  VListItem,
  VListItemSubtitle,
  VListItemTitle,
  VListSubheader,
} from "vuetify/components/VList";
import { VPagination } from "vuetify/components/VPagination";

import {
  NOTIFICATION_TYPE_LABELS,
  type InboxNotification,
  type NotificationType,
} from "#shared/types/notification";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import NotificationTypeIcon from "@/components/notifications/NotificationTypeIcon.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import { useAction } from "@/composables/useAction";
import { useCourseClasses } from "@/composables/useCatalog";
import { usePagedList } from "@/composables/usePagedList";
import { useUnreadCount } from "@/composables/useUnreadCount";
import { useNoticeStore } from "@/stores/notice";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices } from "@/utils/form";
import { formatDateTime, formatRelative, isoDate } from "@/utils/format";
import { markdownToText } from "@/utils/markdown";

definePage({ meta: { title: "Hộp thư thông báo" } });

const queryCache = useQueryCache();
const notice = useNoticeStore();
const unread = useUnreadCount();
const unreadOnly = ref(false);
const search = ref<string | null>("");
const term = refDebounced(
  computed(() => search.value?.trim() || undefined),
  350,
);
const notificationType = ref<NotificationType | null>(null);
const hasFilters = computed(() => Boolean(term.value || notificationType.value));
const list = usePagedList({
  key: ["notifications", "inbox"],
  limit: 15,
  filters: () => ({
    unread_only: unreadOnly.value || undefined,
    search: term.value,
    type: notificationType.value ?? undefined,
  }),
  load: (query) => unwrap(api.GET("/notifications/inbox", { params: { query } })),
});
const pages = computed(() => Math.max(1, Math.ceil(list.total.value / list.limit.value)));
const classes = useCourseClasses(() => list.items.value.some((item) => item.course_class_id));

const FILTERS = [
  { value: false, label: "Tất cả" },
  { value: true, label: "Chưa đọc" },
] as const;

function dayLabel(value: string | null) {
  if (!value) return "Khác";
  const day = isoDate(new Date(value));
  const today = new Date();
  if (day === isoDate(today)) return "Hôm nay";
  today.setDate(today.getDate() - 1);
  if (day === isoDate(today)) return "Hôm qua";
  today.setDate(today.getDate() - 6);
  return new Date(value) >= today ? "Tuần này" : "Trước đó";
}

const groups = computed(() => {
  const result: { label: string; items: InboxNotification[] }[] = [];
  for (const item of list.items.value) {
    const label = dayLabel(item.published_at);
    const last = result.at(-1);
    if (last?.label === label) last.items.push(item);
    else result.push({ label, items: [item] });
  }
  return result;
});

const markAll = useAction(async () => {
  const pending = list.items.value.filter((item) => !item.read_at);
  for (const item of pending) {
    await ensure(
      api.POST("/notifications/{notification_id}/read", {
        params: { path: { notification_id: item.id } },
      }),
      { 404: "Không tìm thấy thông báo." },
    );
  }
  await queryCache.invalidateQueries({ key: ["notifications"] });
  notice.show(`Đã đánh dấu ${pending.length} thông báo là đã đọc.`);
});
</script>

<template>
  <div>
    <PageHeader
      description="Thông báo từ phòng đào tạo, quản trị viên và giảng viên các lớp bạn tham gia."
      eyebrow="Thông báo"
      title="Hộp thư thông báo"
    >
      <template #actions>
        <AppButton
          :disabled="!list.items.value.some((item) => !item.read_at)"
          :loading="markAll.pending.value"
          :prepend-icon="CheckCheck"
          @click="markAll.run()"
          tone="tonal"
        >
          Đánh dấu tất cả đã đọc
        </AppButton>
      </template>
    </PageHeader>

    <div class="mb-4 grid gap-3 sm:grid-cols-[minmax(0,24rem)_14rem]">
      <AppTextField
        v-model="search"
        clearable
        hide-details
        label="Tìm theo tiêu đề hoặc nội dung"
        maxlength="200"
        :prepend-inner-icon="Search"
      />
      <AppSelect
        v-model="notificationType"
        clearable
        hide-details
        :items="choices(NOTIFICATION_TYPE_LABELS)"
        label="Loại thông báo"
      />
    </div>

    <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
      <VBtnToggle
        v-model="unreadOnly"
        aria-label="Lọc thông báo"
        base-color="surface"
        class="border-line bg-card h-10 rounded-full border p-1"
        color="primary"
        mandatory
        variant="flat"
      >
        <VBtn
          v-for="filter in FILTERS"
          :key="filter.label"
          class="h-8 rounded-full px-4 text-sm font-bold tracking-normal normal-case"
          :class="unreadOnly === filter.value ? 'text-on-primary' : 'text-ink-soft'"
          :value="filter.value"
        >
          {{ filter.label }}
          <VChip
            v-if="filter.value && unread > 0"
            class="ml-2 h-5 px-1.5 text-[11px] font-extrabold"
            :class="unreadOnly ? 'text-on-primary bg-white/20' : 'bg-primary text-on-primary'"
            size="x-small"
            variant="flat"
          >
            {{ unread > 99 ? "99+" : unread }}
          </VChip>
        </VBtn>
      </VBtnToggle>
      <div class="text-ink-mute flex items-center gap-1 text-xs">
        <span>{{ list.total.value }} thông báo</span>
        <AppButton
          aria-label="Làm mới hộp thư"
          :icon="RefreshCw"
          :loading="list.isLoading.value"
          size="small"
          @click="list.refetch()"
          tone="text"
        />
      </div>
    </div>

    <VCard
      class="border-line bg-card overflow-hidden rounded-3xl border shadow-[0_24px_60px_-48px_rgb(31_96_91/0.45)]"
      variant="flat"
    >
      <ErrorState v-if="list.failure.value" :title="list.failure.value" @retry="list.refetch()" />
      <EmptyState
        v-else-if="!list.items.value.length"
        :description="
          hasFilters
            ? 'Thử đổi từ khóa hoặc bộ lọc.'
            : unreadOnly
              ? 'Bạn đã đọc hết thông báo. Thật gọn gàng!'
              : 'Thông báo mới sẽ xuất hiện ở đây.'
        "
        :icon="unreadOnly && !hasFilters ? CheckCheck : Inbox"
        :loading="list.isLoading.value"
        :title="
          hasFilters
            ? 'Không tìm thấy thông báo phù hợp'
            : unreadOnly
              ? 'Không còn thông báo chưa đọc'
              : 'Hộp thư trống'
        "
      />
      <VList v-else class="py-0" lines="three">
        <template v-for="group in groups" :key="group.label">
          <VListSubheader
            class="border-line bg-canvas/60 text-ink-mute min-h-9 border-b px-5 text-[11px] font-extrabold tracking-[0.14em] uppercase opacity-100 sm:px-7"
          >
            {{ group.label }}
          </VListSubheader>
          <template v-for="(item, index) in group.items" :key="item.id">
            <VDivider v-if="index > 0" />
            <VListItem
              class="group px-5 py-4 sm:px-7"
              :class="item.read_at ? '' : 'bg-brand-50/40'"
              :to="`/notifications/${item.id}`"
            >
              <template #prepend>
                <NotificationTypeIcon
                  class="mr-4 self-start"
                  :type="item.type"
                  :unread="!item.read_at"
                />
              </template>
              <p class="text-ink-mute flex flex-wrap items-center gap-x-2 gap-y-1 text-xs">
                <span class="text-brand-700 font-bold">{{
                  NOTIFICATION_TYPE_LABELS[item.type]
                }}</span>
                <template v-if="item.course_class_id">
                  <span aria-hidden="true">·</span>
                  <span class="font-semibold">{{ classes.label(item.course_class_id) }}</span>
                </template>
                <span v-if="!item.read_at" class="sr-only">, chưa đọc</span>
              </p>
              <VListItemTitle
                class="mt-0.5 line-clamp-2 text-[15px] leading-6 whitespace-normal"
                :class="item.read_at ? 'text-ink-soft font-semibold' : 'text-ink font-extrabold'"
              >
                {{ item.title }}
              </VListItemTitle>
              <VListItemSubtitle class="text-ink-mute mt-1 text-sm leading-6 opacity-100">
                {{ markdownToText(item.content) }}
              </VListItemSubtitle>
              <template #append>
                <div class="ml-3 flex flex-col items-end gap-2 self-start pt-0.5">
                  <time
                    class="text-xs whitespace-nowrap"
                    :class="item.read_at ? 'text-ink-mute' : 'text-brand-700 font-bold'"
                    :datetime="item.published_at ?? undefined"
                    :title="formatDateTime(item.published_at)"
                  >
                    {{ formatRelative(item.published_at) }}
                  </time>
                  <ChevronRight
                    aria-hidden="true"
                    class="text-ink-mute transition-transform group-hover:translate-x-0.5 motion-reduce:transition-none"
                    :size="16"
                  />
                </div>
              </template>
            </VListItem>
          </template>
        </template>
      </VList>
      <div
        v-if="pages > 1"
        class="border-line flex items-center justify-between gap-3 border-t px-5 py-3 sm:px-7"
      >
        <span class="text-ink-mute text-xs">Trang {{ list.page.value }}/{{ pages }}</span>
        <VPagination
          v-model="list.page.value"
          active-color="primary"
          density="comfortable"
          :length="pages"
          :next-icon="ChevronRight"
          :prev-icon="ChevronLeft"
          rounded="lg"
          :total-visible="5"
        />
      </div>
    </VCard>
    <p class="text-ink-mute mt-4 flex items-center gap-2 text-xs">
      <Bell aria-hidden="true" :size="14" /> Mở một thông báo để xem đầy đủ nội dung; thông báo sẽ
      được đánh dấu đã đọc.
    </p>
  </div>
</template>
