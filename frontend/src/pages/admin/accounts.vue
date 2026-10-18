<script setup lang="ts">
import { Pencil, Plus, RotateCcw, UserCog } from "@lucide/vue";
import { ref, watch } from "vue";
import { api } from "@/api/client";
import { assertOk, describeFailure } from "@/api/errors";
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

const items = ref<User[]>([]);
const total = ref(0);
const page = ref(1);
const limit = ref(20);
const pending = ref(false);
const failure = ref<string | null>(null);

const formOpen = ref(false);
const editing = ref<User | null>(null);
const passwordOpen = ref(false);
const passwordTarget = ref<User | null>(null);
const snackbar = ref(false);
const notice = ref("");

async function load() {
  pending.value = true;
  failure.value = null;
  try {
    const { data, response } = await api.GET("/auth/users", {
      params: { query: { page: page.value, limit: limit.value } },
    });
    assertOk(response);
    items.value = data?.items ?? [];
    total.value = data?.total ?? 0;
  } catch (error) {
    failure.value = describeFailure(error);
    items.value = [];
    total.value = 0;
  } finally {
    pending.value = false;
  }
}

watch([page, limit], load, { immediate: true });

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

async function onSaved(message: string) {
  notice.value = message;
  snackbar.value = true;
  await load();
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

    <v-card>
      <v-data-table-server
        v-model:items-per-page="limit"
        v-model:page="page"
        :headers="headers"
        :items="items"
        :items-length="total"
        :items-per-page-options="[10, 20, 50, 100]"
        :loading="pending"
      >
        <template #item.role="{ item }">
          <v-chip label size="small" variant="tonal">{{ ROLE_LABELS[item.role] }}</v-chip>
        </template>

        <template #item.status="{ item }">
          <v-chip label size="small" variant="tonal">
            <template #prepend>
              <span aria-hidden="true" class="size-2 rounded-full" :class="USER_STATUS_DOT[item.status]" />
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
            @retry="load"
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
