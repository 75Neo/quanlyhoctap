<script setup lang="ts">
import { Pencil, Plus, RotateCcw, RefreshCw, UserCog, UsersRound } from "@lucide/vue";
import { useQuery, useQueryCache } from "@pinia/colada";
import { computed, ref } from "vue";
import { api } from "@/api/client";
import { ApiError, assertOk, describeFailure } from "@/api/errors";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AccountFormDialog from "@/features/accounts/AccountFormDialog.vue";
import ResetPasswordDialog from "@/features/accounts/ResetPasswordDialog.vue";
import { ROLE_LABELS } from "@/types/role";
import { USER_STATUS_DOT, USER_STATUS_LABELS, type User } from "@/types/user";

definePage({ meta: { roles: ["ADMIN"], title: "Tài khoản" } });

interface Header {
  title: string;
  key: string;
  sortable?: boolean;
  align?: "start" | "center" | "end";
}

const headers: Header[] = [
  { title: "Họ và tên", key: "full_name" },
  { title: "Email", key: "email" },
  { title: "Vai trò", key: "role" },
  { title: "Trạng thái", key: "status" },
  { title: "Ngày tạo", key: "created_at" },
  { title: "Hành động", key: "actions", sortable: false, align: "end" },
];

const dateFormat = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short" });

const page = ref(1);
const limit = ref(20);
const queryCache = useQueryCache();
const { data, error, isLoading, refetch } = useQuery({
  key: () => ["admin", "users", page.value, limit.value],
  staleTime: 30_000,
  query: async () => {
    const { data, response } = await api.GET("/auth/users", {
      params: { query: { page: page.value, limit: limit.value } },
    });
    assertOk(response);
    if (!data) throw new ApiError("Không nhận được danh sách tài khoản.", response.status);
    return data;
  },
});
const items = computed<User[]>(() => data.value?.items ?? []);
const total = computed(() => data.value?.total ?? 0);
const failure = computed(() => (error.value ? describeFailure(error.value) : null));

const formOpen = ref(false);
const editing = ref<User | null>(null);
const passwordOpen = ref(false);
const passwordTarget = ref<User | null>(null);
const snackbar = ref(false);
const notice = ref("");
function startCreate() {
  editing.value = null;
  formOpen.value = true;
}

function startEdit(account: User) {
  editing.value = account;
  formOpen.value = true;
}

function startResetPassword(account: User) {
  passwordTarget.value = account;
  passwordOpen.value = true;
}

function onSaved(message: string) {
  notice.value = message;
  snackbar.value = true;
  // Refresh errors belong to the list query, not to the successful save action.
  void queryCache.invalidateQueries({ key: ["admin", "users"] }).catch(() => {});
}
</script>

<template>
  <div>
    <PageHeader
      description="Tài khoản dùng để đăng nhập vào hệ thống, gồm cả tài khoản giảng viên và sinh viên."
      title="Tài khoản"
    >
      <template #actions>
        <v-btn color="primary" :prepend-icon="Plus" variant="flat" @click="startCreate">
          Thêm tài khoản
        </v-btn>
      </template>
    </PageHeader>

    <v-alert v-if="failure" class="mb-4" type="error" variant="tonal">{{ failure }}</v-alert>

    <v-card class="data-panel">
      <div class="panel-toolbar">
        <div class="flex min-w-0 items-center gap-3">
          <span class="panel-toolbar-icon"><UsersRound :size="18" :stroke-width="1.7" /></span>
          <div>
            <p class="panel-toolbar-title">Danh sách tài khoản</p>
            <p class="panel-toolbar-subtitle">{{ total }} tài khoản trong hệ thống</p>
          </div>
        </div>
        <v-btn
          :prepend-icon="RefreshCw"
          variant="text"
          size="small"
          :loading="isLoading"
          @click="refetch()"
          >Làm mới</v-btn
        >
      </div>
      <v-data-table-server
        v-model:items-per-page="limit"
        v-model:page="page"
        :headers="headers"
        :items="items"
        :items-length="total"
        :items-per-page-options="[10, 20, 50, 100]"
        :loading="isLoading"
      >
        <template #item.role="{ item }">
          <v-chip label size="small" variant="tonal">{{ ROLE_LABELS[item.role] }}</v-chip>
        </template>

        <template #item.status="{ item }">
          <v-chip label size="small" variant="tonal">
            <template #prepend>
              <span
                aria-hidden="true"
                class="size-2 rounded-full"
                :class="USER_STATUS_DOT[item.status]"
              />
            </template>
            {{ USER_STATUS_LABELS[item.status] }}
          </v-chip>
        </template>

        <template #item.created_at="{ item }">
          <span class="whitespace-nowrap">{{ dateFormat.format(new Date(item.created_at)) }}</span>
        </template>

        <template #item.actions="{ item }">
          <v-btn
            :aria-label="`Sửa tài khoản ${item.full_name}`"
            :icon="Pencil"
            size="small"
            variant="text"
            @click="startEdit(item)"
          />
          <v-btn
            :aria-label="`Đặt lại mật khẩu cho ${item.full_name}`"
            :icon="RotateCcw"
            size="small"
            variant="text"
            @click="startResetPassword(item)"
          />
        </template>

        <template #no-data>
          <ErrorState
            v-if="failure"
            description="Không tải được danh sách tài khoản."
            :title="failure"
            @retry="refetch()"
          />
          <EmptyState
            v-else
            :icon="UserCog"
            description="Tạo tài khoản đầu tiên bằng nút phía trên."
            title="Chưa có tài khoản nào"
          />
        </template>
      </v-data-table-server>
    </v-card>

    <AccountFormDialog v-model="formOpen" :account="editing" @saved="onSaved" />
    <ResetPasswordDialog v-model="passwordOpen" :account="passwordTarget" @saved="onSaved" />

    <v-snackbar v-model="snackbar" :timeout="4000">{{ notice }}</v-snackbar>
  </div>
</template>
