<script setup lang="ts">
import { ArrowLeft, CalendarClock, CheckCheck, Send } from "@lucide/vue";
import { useQuery, useQueryCache } from "@pinia/colada";
import { computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { VCard } from "vuetify/components/VCard";
import { VSkeletonLoader } from "vuetify/components/VSkeletonLoader";

import { NOTIFICATION_STATUS, NOTIFICATION_TYPE_LABELS } from "#shared/types/notification";
import ErrorState from "@/components/ErrorState.vue";
import MarkdownContent from "@/components/markdown/MarkdownContent.vue";
import NotificationTypeIcon from "@/components/notifications/NotificationTypeIcon.vue";
import AppButton from "@/components/ui/AppButton.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCourseClasses } from "@/composables/useCatalog";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";
import { formatDateTime } from "@/utils/format";

definePage({ meta: { title: "Chi tiết thông báo" } });

const route = useRoute("/(app)/notifications/[id]");
const router = useRouter();
const session = useSessionStore();
const queryCache = useQueryCache();

const detail = useQuery({
  key: () => ["notifications", "detail", route.params.id],
  query: () =>
    unwrap(
      api.GET("/notifications/{notification_id}", {
        params: { path: { notification_id: route.params.id } },
      }),
      { 404: "Thông báo không tồn tại hoặc đã bị thu hồi." },
    ),
});
const item = computed(() => detail.data.value);
const failure = computed(() => (detail.error.value ? describeFailure(detail.error.value) : null));
const isSender = computed(() => item.value?.sender_id === session.user?.id);
const classes = useCourseClasses(() => Boolean(item.value?.course_class_id));

watch(
  item,
  async (value) => {
    if (!value || value.read_at || value.sender_id === session.user?.id) return;
    const response = await api.POST("/notifications/{notification_id}/read", {
      params: { path: { notification_id: value.id } },
    });
    if (!response.response.ok) return;
    void queryCache.invalidateQueries({ key: ["notifications", "inbox"] });
    void queryCache.invalidateQueries({ key: ["notifications", "unread-count"] });
  },
  { immediate: true },
);

const backTo = computed(() => (isSender.value ? "/notifications/sent" : "/notifications"));
function back() {
  const previous = router.options.history.state.back;
  if (typeof previous === "string" && previous.startsWith(backTo.value)) router.back();
  else void router.push(backTo.value);
}
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <AppButton class="mb-4 -ml-2" :prepend-icon="ArrowLeft" @click="back" tone="text">
      {{ isSender ? "Thông báo đã soạn" : "Hộp thư thông báo" }}
    </AppButton>

    <VCard
      class="border-line bg-card overflow-hidden rounded-3xl border shadow-[0_24px_60px_-48px_rgb(31_96_91/0.45)]"
      variant="flat"
    >
      <ErrorState v-if="failure" :title="failure" @retry="detail.refetch()" />
      <VSkeletonLoader
        v-else-if="!item"
        class="bg-transparent p-4"
        type="list-item-avatar-three-line, paragraph, paragraph"
      />
      <article v-else>
        <header class="border-line border-b px-6 pt-7 pb-6 sm:px-10 sm:pt-9">
          <div class="flex items-center gap-4">
            <NotificationTypeIcon size="lg" :type="item.type" />
            <div class="min-w-0">
              <p class="text-brand-700 text-xs font-extrabold tracking-[0.14em] uppercase">
                Thông báo {{ NOTIFICATION_TYPE_LABELS[item.type].toLowerCase() }}
              </p>
              <p v-if="item.course_class_id" class="text-ink-soft mt-0.5 truncate text-sm">
                Lớp {{ classes.label(item.course_class_id) }}
              </p>
            </div>
          </div>
          <h1
            class="text-ink mt-6 text-2xl leading-tight font-extrabold tracking-[-0.03em] sm:text-3xl"
          >
            {{ item.title }}
          </h1>
          <div class="text-ink-mute mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs">
            <span class="inline-flex items-center gap-1.5">
              <component
                :is="item.published_at ? Send : CalendarClock"
                aria-hidden="true"
                :size="14"
              />
              {{
                item.published_at
                  ? `Gửi lúc ${formatDateTime(item.published_at)}`
                  : `Cập nhật ${formatDateTime(item.updated_at)}`
              }}
            </span>
            <span v-if="item.read_at" class="inline-flex items-center gap-1.5">
              <CheckCheck aria-hidden="true" :size="14" /> Đã đọc
            </span>
            <StatusChip v-if="isSender" :status="NOTIFICATION_STATUS[item.status]" />
          </div>
        </header>
        <div class="px-6 py-7 sm:px-10 sm:py-9">
          <MarkdownContent :source="item.content" />
        </div>
      </article>
    </VCard>
  </div>
</template>
