<script setup lang="ts">
import { Check, ClipboardCheck, ClipboardCopy, KeyRound, RefreshCcw, Search, X } from "@lucide/vue";
import { useMutation, useQuery, useQueryCache } from "@pinia/colada";
import { refDebounced, useClipboard } from "@vueuse/core";
import { computed, ref, watch } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VSpacer } from "vuetify/components/VGrid";
import { VTextField } from "vuetify/components/VTextField";

import type { components } from "#shared/types/api";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import { api } from "@/utils/api";
import { ApiError, assertOk, describeFailure } from "@/utils/api-errors";
import { choices } from "@/utils/form";

definePage({ meta: { roles: ["ADMIN"], title: "Yêu cầu khôi phục mật khẩu" } });

type Ticket = components["schemas"]["RecoveryTicketResponse"];
type Status = "PENDING" | "ISSUED" | "EXPIRED" | "REJECTED" | "COMPLETED";
const statusLabels: Record<Status, string> = {
  PENDING: "Chờ duyệt",
  ISSUED: "Đã cấp link",
  EXPIRED: "Hết hạn",
  REJECTED: "Đã từ chối",
  COMPLETED: "Đã đặt lại",
};
const dateFormat = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short", timeStyle: "short" });
const statusTone: Record<Status, string> = {
  PENDING: "bg-warning",
  ISSUED: "bg-info",
  EXPIRED: "bg-ink-mute",
  REJECTED: "bg-error",
  COMPLETED: "bg-success",
};
const filterOptions = [{ title: "Tất cả", value: "" }, ...choices(statusLabels)];
const headers = [
  { title: "Email", key: "email", sortable: false },
  { title: "Thời gian yêu cầu", key: "created_at", sortable: false },
  { title: "Trạng thái", key: "status", sortable: false },
  { title: "Xử lý", key: "actions", sortable: false, align: "end" as const },
];

const page = ref(1);
const limit = ref(20);
const filter = ref<Status | "">("PENDING");
const search = ref<string | null>("");
const debouncedSearch = refDebounced(search, 350);
const term = computed(() => debouncedSearch.value?.trim() || undefined);
watch([filter, term], () => {
  page.value = 1;
});
const queryCache = useQueryCache();
const {
  data: tickets,
  error: queryError,
  isLoading: loading,
  refetch,
} = useQuery({
  key: () => ["admin", "recovery", filter.value, term.value ?? "", page.value, limit.value],
  staleTime: 15_000,
  query: async () => {
    const { data, response } = await api.GET("/auth/password-recovery-requests", {
      params: {
        query: {
          page: page.value,
          limit: limit.value,
          status: filter.value || undefined,
          search: term.value,
        },
      },
    });
    assertOk(response);
    if (!data) throw new ApiError("Không nhận được danh sách yêu cầu.", response.status);
    return data;
  },
});
const items = computed<Ticket[]>(() => tickets.value?.items ?? []);
const total = computed(() => tickets.value?.total ?? 0);
const actionError = ref<string | null>(null);
const failure = computed(
  () => actionError.value ?? (queryError.value ? describeFailure(queryError.value) : null),
);
const notice = ref("");
const confirmation = ref<Ticket | null>(null);
const issuedUrl = ref("");
const issuedTicket = ref<Ticket | null>(null);
const { mutateAsync: approveRequest, isLoading: approving } = useMutation({
  mutation: async (id: string) => {
    const { data, response } = await api.POST(
      "/auth/password-recovery-requests/{request_id}/approve",
      {
        params: { path: { request_id: id } },
      },
    );
    assertOk(response);
    if (!data) throw new ApiError("Máy chủ không trả về liên kết khôi phục.", response.status);
    issuedUrl.value = data.reset_url;
    return data.request;
  },
  onSuccess: () => {
    void queryCache.invalidateQueries({ key: ["admin", "recovery"] }).catch(() => {});
  },
});
const { mutateAsync: rejectRequest, isLoading: rejecting } = useMutation({
  mutation: async (id: string) => {
    const { response } = await api.POST("/auth/password-recovery-requests/{request_id}/reject", {
      params: { path: { request_id: id } },
    });
    assertOk(response);
  },
  onSuccess: () => {
    void queryCache.invalidateQueries({ key: ["admin", "recovery"] }).catch(() => {});
  },
});
const { mutateAsync: recordSent, isLoading: recording } = useMutation({
  mutation: async (id: string) => {
    const { response } = await api.POST("/auth/password-recovery-requests/{request_id}/mark-sent", {
      params: { path: { request_id: id } },
    });
    assertOk(response);
  },
  onSuccess: () => {
    void queryCache.invalidateQueries({ key: ["admin", "recovery"] }).catch(() => {});
  },
});
const processing = computed(() => approving.value || rejecting.value || recording.value);

async function approve() {
  if (!confirmation.value) return;
  actionError.value = null;
  try {
    issuedTicket.value = await approveRequest(confirmation.value.id);
    confirmation.value = null;
  } catch (error) {
    actionError.value = describeFailure(error);
  }
}

async function reject(ticket: Ticket) {
  actionError.value = null;
  try {
    await rejectRequest(ticket.id);
    notice.value = "Đã từ chối yêu cầu.";
  } catch (error) {
    actionError.value = describeFailure(error);
  }
}

async function markSent(ticket: Ticket) {
  actionError.value = null;
  try {
    await recordSent(ticket.id);
    notice.value = "Đã ghi nhận việc gửi email.";
    issuedUrl.value = "";
    issuedTicket.value = null;
  } catch (error) {
    actionError.value = describeFailure(error);
  }
}

const { copy, copied, isSupported: canCopy } = useClipboard({ copiedDuring: 2500 });

async function copyLink() {
  await copy(issuedUrl.value);
  notice.value = copied.value
    ? "Đã sao chép link. Chỉ gửi đến đúng email đã đăng ký."
    : "Không thể sao chép tự động. Bạn có thể chọn và sao chép đường dẫn bên dưới.";
}

function closeLink() {
  issuedUrl.value = "";
  issuedTicket.value = null;
}
</script>

<template>
  <div>
    <PageHeader
      description="Xác minh danh tính người yêu cầu trước khi cấp link. Gửi thủ công qua email chính thức của trường."
      eyebrow="Quản trị"
      title="Yêu cầu khôi phục mật khẩu"
    />

    <AppAlert v-if="failure" class="mb-5" type="error">{{ failure }}</AppAlert>
    <AppAlert v-if="notice" class="mb-5" closable type="info" @click:close="notice = ''">
      {{ notice }}
    </AppAlert>

    <DataPanel :icon="KeyRound" :subtitle="`${total} yêu cầu phù hợp`" title="Danh sách yêu cầu">
      <template #actions>
        <AppButton
          aria-label="Làm mới"
          :icon="RefreshCcw"
          :loading="loading"
          size="small"
          @click="refetch()"
          tone="text"
        />
      </template>
      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7">
        <AppTextField
          v-model="search"
          clearable
          hide-details
          label="Tìm theo email"
          maxlength="254"
          :prepend-inner-icon="Search"
        />
        <AppSelect v-model="filter" hide-details :items="filterOptions" label="Trạng thái" />
      </div>

      <AppDataTable
        v-model:limit="limit"
        v-model:page="page"
        :headers="headers"
        :items="items"
        :total="total"
        :limit-options="[10, 20, 50]"
        :loading="loading"
      >
        <template #item.email="{ item }">
          <span class="text-ink font-bold">{{ item.email }}</span>
        </template>
        <template #item.created_at="{ item }">
          <span class="text-ink-soft whitespace-nowrap">
            {{ dateFormat.format(new Date(item.created_at)) }}
          </span>
        </template>
        <template #item.status="{ item }">
          <span
            class="border-line bg-card text-ink-soft inline-flex items-center gap-2 rounded-full border px-2.5 py-1 text-xs font-semibold"
          >
            <span
              aria-hidden="true"
              class="size-2 rounded-full"
              :class="statusTone[item.status as Status]"
            />
            {{ statusLabels[item.status as Status] }}
          </span>
          <span v-if="item.sent_at" class="text-ink-mute ml-2 text-xs">Đã gửi</span>
        </template>
        <template #item.actions="{ item }">
          <div class="flex justify-end gap-1">
            <template v-if="item.status === 'PENDING'">
              <AppButton
                :disabled="processing"
                :prepend-icon="Check"
                size="small"
                @click="confirmation = item"
                tone="tonal"
              >
                Duyệt
              </AppButton>
              <AppButton
                :aria-label="`Từ chối ${item.email}`"
                :disabled="processing"
                :icon="X"
                size="small"
                @click="reject(item)"
                tone="text"
              />
            </template>
            <AppButton
              v-else-if="item.status === 'ISSUED' && !item.sent_at"
              :disabled="processing"
              size="small"
              @click="markSent(item)"
              tone="text"
            >
              Đánh dấu đã gửi
            </AppButton>
          </div>
        </template>
        <template #no-data="{ loading }">
          <ErrorState
            v-if="failure && !loading"
            description="Không thể tải danh sách."
            :title="failure"
            @retry="refetch()"
          />
          <EmptyState
            v-else
            :description="term ? 'Thử email hoặc trạng thái khác.' : undefined"
            :icon="KeyRound"
            :loading="loading"
            title="Không có yêu cầu phù hợp"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <VDialog
      max-width="480"
      :model-value="Boolean(confirmation)"
      @update:model-value="confirmation = null"
    >
      <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
        <VCardTitle class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          Duyệt yêu cầu khôi phục
        </VCardTitle>
        <VCardText class="text-ink-soft text-sm leading-7">
          Đã xác minh danh tính của <strong class="text-ink">{{ confirmation?.email }}</strong> qua
          kênh tin cậy của trường? Sau khi duyệt, link chỉ hiển thị một lần và hết hạn sau 2 giờ.
        </VCardText>
        <VCardActions class="gap-2 px-6 pb-5">
          <VSpacer />
          <AppButton :disabled="processing" @click="confirmation = null" tone="text">Huỷ</AppButton>
          <AppButton :loading="processing" @click="approve" tone="primary">
            Xác nhận cấp link
          </AppButton>
        </VCardActions>
      </VCard>
    </VDialog>

    <VDialog max-width="620" :model-value="Boolean(issuedUrl)" persistent>
      <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
        <VCardTitle class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
          Link khôi phục đã được cấp
        </VCardTitle>
        <VCardText>
          <p class="text-ink-soft mb-4 text-sm leading-7">
            Gửi link dưới đây <strong class="text-ink">chỉ đến {{ issuedTicket?.email }}</strong>
            bằng hệ thống email của trường. Link không thể xem lại sau khi đóng cửa sổ.
          </p>
          <VTextField
            hide-details
            label="Liên kết khôi phục"
            :model-value="issuedUrl"
            readonly
            color="primary"
            density="comfortable"
            rounded="lg"
            variant="outlined"
          />
          <AppButton
            v-if="canCopy"
            class="mt-3"
            :prepend-icon="copied ? ClipboardCheck : ClipboardCopy"
            @click="copyLink"
            tone="tonal"
          >
            {{ copied ? "Đã sao chép" : "Sao chép link" }}
          </AppButton>
        </VCardText>
        <VCardActions class="gap-2 px-6 pb-5">
          <VSpacer />
          <AppButton :disabled="processing" @click="closeLink" tone="text">Đóng</AppButton>
          <AppButton
            v-if="issuedTicket"
            :loading="processing"
            @click="markSent(issuedTicket)"
            tone="primary"
          >
            Đã gửi email
          </AppButton>
        </VCardActions>
      </VCard>
    </VDialog>
  </div>
</template>
