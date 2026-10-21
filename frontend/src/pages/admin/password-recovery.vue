<script setup lang="ts">
import { Check, ClipboardCopy, KeyRound, RefreshCcw, X } from "@lucide/vue";
import { ref, watch } from "vue";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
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

const items = ref<Ticket[]>([]);
const total = ref(0);
const page = ref(1);
const limit = ref(20);
const filter = ref<Status | "">("PENDING");
const loading = ref(false);
const processing = ref(false);
const failure = ref<string | null>(null);
const notice = ref("");
const confirmation = ref<Ticket | null>(null);
const issuedUrl = ref("");
const issuedTicket = ref<Ticket | null>(null);

async function load() {
  loading.value = true;
  failure.value = null;
  try {
    const { data, response } = await api.GET("/auth/password-recovery-requests", {
      params: { query: { page: page.value, limit: limit.value, status: filter.value || undefined } },
    });
    assertOk(response);
    items.value = data?.items ?? [];
    total.value = data?.total ?? 0;
  } catch (error) {
    failure.value = describeFailure(error);
    items.value = [];
    total.value = 0;
  } finally {
    loading.value = false;
  }
}

watch([page, limit, filter], load, { immediate: true });

async function approve() {
  if (!confirmation.value) return;
  processing.value = true;
  failure.value = null;
  try {
    const { data, response } = await api.POST("/auth/password-recovery-requests/{request_id}/approve", {
      params: { path: { request_id: confirmation.value.id } },
    });
    assertOk(response);
    if (!data) throw new Error("No link returned");
    issuedUrl.value = data.reset_url;
    issuedTicket.value = data.request;
    confirmation.value = null;
    await load();
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    processing.value = false;
  }
}

async function reject(ticket: Ticket) {
  processing.value = true;
  failure.value = null;
  try {
    const { response } = await api.POST("/auth/password-recovery-requests/{request_id}/reject", {
      params: { path: { request_id: ticket.id } },
    });
    assertOk(response);
    notice.value = "Đã từ chối yêu cầu.";
    await load();
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    processing.value = false;
  }
}

async function markSent(ticket: Ticket) {
  processing.value = true;
  failure.value = null;
  try {
    const { response } = await api.POST("/auth/password-recovery-requests/{request_id}/mark-sent", {
      params: { path: { request_id: ticket.id } },
    });
    assertOk(response);
    notice.value = "Đã ghi nhận việc gửi email.";
    issuedUrl.value = "";
    issuedTicket.value = null;
    await load();
  } catch (error) {
    failure.value = describeFailure(error);
  } finally {
    processing.value = false;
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
        <v-btn :prepend-icon="RefreshCcw" variant="tonal" @click="load">Làm mới</v-btn>
      </template>
    </PageHeader>

    <v-alert v-if="failure" class="mb-4" type="error" variant="tonal">{{ failure }}</v-alert>
    <v-alert v-if="notice" class="mb-4" type="info" variant="tonal" closable @click:close="notice = ''">
      {{ notice }}
    </v-alert>

    <v-card>
      <div class="px-4 pt-4 max-w-xs">
        <v-select
          v-model="filter"
          density="comfortable"
          label="Lọc trạng thái"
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
          <v-chip size="small" label variant="tonal">{{ statusLabels[item.status as Status] }}</v-chip>
          <span v-if="item.sent_at" class="ml-2 text-xs text-ink-soft">Đã gửi</span>
        </template>
        <template #item.actions="{ item }">
          <template v-if="item.status === 'PENDING'">
            <v-btn :disabled="processing" :prepend-icon="Check" color="primary" size="small" variant="tonal" @click="confirmation = item">Duyệt</v-btn>
            <v-btn :disabled="processing" :icon="X" size="small" variant="text" :aria-label="`Từ chối ${item.email}`" @click="reject(item)" />
          </template>
          <v-btn
            v-else-if="item.status === 'ISSUED' && !item.sent_at"
            :disabled="processing"
            size="small"
            variant="text"
            @click="markSent(item)"
          >Đánh dấu đã gửi</v-btn>
        </template>
        <template #no-data>
          <ErrorState v-if="failure" :title="failure" description="Không thể tải danh sách." @retry="load" />
          <EmptyState v-else :icon="KeyRound" title="Không có yêu cầu" description="Chưa có yêu cầu nào thuộc trạng thái đã chọn." />
        </template>
      </v-data-table-server>
    </v-card>

    <v-dialog :model-value="Boolean(confirmation)" max-width="480" @update:model-value="confirmation = null">
      <v-card>
        <v-card-title class="text-base font-bold">Duyệt yêu cầu khôi phục</v-card-title>
        <v-card-text>
          Đã xác minh danh tính của <strong>{{ confirmation?.email }}</strong> qua kênh tin cậy của trường?
          Sau khi duyệt, link chỉ hiển thị một lần và hết hạn sau 2 giờ.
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
          <v-btn class="mt-3" :prepend-icon="ClipboardCopy" variant="tonal" @click="copyLink">Sao chép link</v-btn>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :disabled="processing" variant="text" @click="closeLink">Đóng</v-btn>
          <v-btn v-if="issuedTicket" color="primary" :loading="processing" @click="markSent(issuedTicket)">
            Đã gửi email
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>
