<script setup lang="ts">
import { Check, ClipboardCopy, KeyRound, RefreshCcw, X } from "@lucide/vue";
import { useMutation, useQuery, useQueryCache } from "@pinia/colada";
import { computed, ref } from "vue";
import { api } from "@/api/client";
import { ApiError, assertOk, describeFailure } from "@/api/errors";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import type { components } from "@/api/schema";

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
const headers = [
  { title: "Email", key: "email", sortable: false },
  { title: "Thời gian yêu cầu", key: "created_at", sortable: false },
  { title: "Trạng thái", key: "status", sortable: false },
  { title: "Xử lý", key: "actions", sortable: false, align: "end" as const },
];

const page = ref(1);
const limit = ref(20);
const filter = ref<Status | "">("PENDING");
const queryCache = useQueryCache();
const {
  data: tickets,
  error: queryError,
  isLoading: loading,
  refetch,
} = useQuery({
  key: () => ["admin", "recovery", filter.value, page.value, limit.value],
  staleTime: 15_000,
  query: async () => {
    const { data, response } = await api.GET("/auth/password-recovery-requests", {
      params: {
        query: { page: page.value, limit: limit.value, status: filter.value || undefined },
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
    // This single-use secret must never enter Pinia Colada's mutation cache.
    issuedUrl.value = data.reset_url;
    return data.request;
  },
  onSuccess: () => {
    // A failed list refresh must not turn a completed action into a failed mutation.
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

async function copyLink() {
  try {
    await navigator.clipboard.writeText(issuedUrl.value);
    notice.value = "Đã sao chép link. Chỉ gửi đến đúng email đã đăng ký.";
  } catch {
    notice.value = "Không thể sao chép tự động. Bạn có thể chọn và sao chép đường dẫn bên dưới.";
  }
}

function closeLink() {
  issuedUrl.value = "";
  issuedTicket.value = null;
}
</script>

<template>
  <div>
    <PageHeader
      title="Yêu cầu khôi phục mật khẩu"
      description="Xác minh danh tính người yêu cầu trước khi cấp link. Gửi thủ công qua email chính thức của trường."
    >
      <template #actions>
        <v-btn :prepend-icon="RefreshCcw" variant="tonal" :loading="loading" @click="refetch()"
          >Làm mới</v-btn
        >
      </template>
    </PageHeader>

    <v-alert v-if="failure" class="mb-4" type="error" variant="tonal">{{ failure }}</v-alert>
    <v-alert
      v-if="notice"
      class="mb-4"
      type="info"
      variant="tonal"
      closable
      @click:close="notice = ''"
    >
      {{ notice }}
    </v-alert>

    <v-card class="data-panel">
      <div class="panel-toolbar flex-wrap gap-3">
        <div class="flex min-w-0 items-center gap-3">
          <span class="panel-toolbar-icon"><KeyRound :size="18" :stroke-width="1.7" /></span>
          <div>
            <p class="panel-toolbar-title">Danh sách yêu cầu</p>
            <p class="panel-toolbar-subtitle">{{ total }} yêu cầu phù hợp</p>
          </div>
        </div>
        <v-select
          v-model="filter"
          class="w-full sm:max-w-56"
          density="comfortable"
          label="Lọc trạng thái"
          hide-details
          :items="[
            { title: 'Chờ duyệt', value: 'PENDING' },
            { title: 'Đã cấp link', value: 'ISSUED' },
            { title: 'Hết hạn', value: 'EXPIRED' },
            { title: 'Đã từ chối', value: 'REJECTED' },
            { title: 'Đã đặt lại', value: 'COMPLETED' },
            { title: 'Tất cả', value: '' },
          ]"
          @update:model-value="page = 1"
        />
      </div>
      <v-data-table-server
        v-model:items-per-page="limit"
        v-model:page="page"
        :headers="headers"
        :items="items"
        :items-length="total"
        :items-per-page-options="[10, 20, 50]"
        :loading="loading"
      >
        <template #item.created_at="{ item }">
          <span class="whitespace-nowrap">{{ dateFormat.format(new Date(item.created_at)) }}</span>
        </template>
        <template #item.status="{ item }">
          <v-chip size="small" label variant="tonal">{{
            statusLabels[item.status as Status]
          }}</v-chip>
          <span v-if="item.sent_at" class="ml-2 text-xs text-ink-soft">Đã gửi</span>
        </template>
        <template #item.actions="{ item }">
          <template v-if="item.status === 'PENDING'">
            <v-btn
              :disabled="processing"
              :prepend-icon="Check"
              color="primary"
              size="small"
              variant="tonal"
              @click="confirmation = item"
              >Duyệt</v-btn
            >
            <v-btn
              :disabled="processing"
              :icon="X"
              size="small"
              variant="text"
              :aria-label="`Từ chối ${item.email}`"
              @click="reject(item)"
            />
          </template>
          <v-btn
            v-else-if="item.status === 'ISSUED' && !item.sent_at"
            :disabled="processing"
            size="small"
            variant="text"
            @click="markSent(item)"
            >Đánh dấu đã gửi</v-btn
          >
        </template>
        <template #no-data>
          <ErrorState
            v-if="failure"
            :title="failure"
            description="Không thể tải danh sách."
            @retry="refetch()"
          />
          <EmptyState
            v-else
            :icon="KeyRound"
            title="Không có yêu cầu"
            description="Chưa có yêu cầu nào thuộc trạng thái đã chọn."
          />
        </template>
      </v-data-table-server>
    </v-card>

    <v-dialog
      :model-value="Boolean(confirmation)"
      max-width="480"
      @update:model-value="confirmation = null"
    >
      <v-card>
        <v-card-title class="text-base font-bold">Duyệt yêu cầu khôi phục</v-card-title>
        <v-card-text>
          Đã xác minh danh tính của <strong>{{ confirmation?.email }}</strong> qua kênh tin cậy của
          trường? Sau khi duyệt, link chỉ hiển thị một lần và hết hạn sau 2 giờ.
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :disabled="processing" variant="text" @click="confirmation = null">Hủy</v-btn>
          <v-btn color="primary" :loading="processing" @click="approve">Xác nhận cấp link</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog :model-value="Boolean(issuedUrl)" max-width="620" persistent>
      <v-card>
        <v-card-title class="text-base font-bold">Link khôi phục đã được cấp</v-card-title>
        <v-card-text>
          <p class="mb-3 text-sm">
            Gửi link dưới đây <strong>chỉ đến {{ issuedTicket?.email }}</strong> bằng hệ thống email
            của trường. Link không thể xem lại sau khi đóng cửa sổ.
          </p>
          <v-text-field :model-value="issuedUrl" readonly label="Liên kết khôi phục" hide-details />
          <v-btn class="mt-3" :prepend-icon="ClipboardCopy" variant="tonal" @click="copyLink"
            >Sao chép link</v-btn
          >
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :disabled="processing" variant="text" @click="closeLink">Đóng</v-btn>
          <v-btn
            v-if="issuedTicket"
            color="primary"
            :loading="processing"
            @click="markSent(issuedTicket)"
          >
            Đã gửi email
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>
