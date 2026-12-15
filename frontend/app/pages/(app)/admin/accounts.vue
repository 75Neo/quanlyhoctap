<script setup lang="ts">
import { Eye, Pencil, Plus, RefreshCw, RotateCcw, Search, UserCog, UsersRound } from "@lucide/vue";
import { useQueryCache } from "@pinia/colada";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";
import { VAvatar } from "vuetify/components/VAvatar";
import { VSnackbar } from "vuetify/components/VSnackbar";

import { ROLE_LABELS, type Role } from "#shared/types/role";
import {
  USER_STATUS_DOT,
  USER_STATUS_LABELS,
  type User,
  type UserStatus,
} from "#shared/types/user";
import AccountDetailDialog from "@/components/accounts/AccountDetailDialog.vue";
import AccountFormDialog from "@/components/accounts/AccountFormDialog.vue";
import ResetPasswordDialog from "@/components/accounts/ResetPasswordDialog.vue";
import DataPanel from "@/components/DataPanel.vue";
import EmptyState from "@/components/EmptyState.vue";
import ErrorState from "@/components/ErrorState.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import { usePagedList } from "@/composables/usePagedList";
import { api } from "@/utils/api";
import { unwrap } from "@/utils/api-errors";
import { choices } from "@/utils/form";

definePage({ meta: { roles: ["ADMIN"], title: "Tài khoản" } });

const headers = [
  { title: "Người dùng", key: "full_name" },
  { title: "Vai trò", key: "role" },
  { title: "Trạng thái", key: "status" },
  { title: "Ngày tạo", key: "created_at" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const dateFormat = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short" });

const search = ref<string | null>("");
const term = refDebounced(search, 350);
const role = ref<Role | null>(null);
const status = ref<UserStatus | null>(null);
const hasFilters = computed(() => Boolean(term.value?.trim() || role.value || status.value));
const queryCache = useQueryCache();
const { page, limit, items, total, failure, isLoading, refetch } = usePagedList({
  key: ["admin", "users"],
  filters: () => ({
    search: term.value?.trim() || undefined,
    role: role.value ?? undefined,
    status: status.value ?? undefined,
  }),
  load: (query) => unwrap(api.GET("/auth/users", { params: { query } })),
});

const formOpen = ref(false);
const editing = ref<User | null>(null);
const passwordOpen = ref(false);
const passwordTarget = ref<User | null>(null);
const detailOpen = ref(false);
const detailId = ref<string | null>(null);
const notice = ref("");

function initials(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((word) => word[0]?.toUpperCase() ?? "")
    .join("");
}

function startCreate() {
  editing.value = null;
  formOpen.value = true;
}

function startEdit(account: User) {
  editing.value = account;
  formOpen.value = true;
}

function showDetail(account: User) {
  detailId.value = account.id;
  detailOpen.value = true;
}

function startResetPassword(account: User) {
  passwordTarget.value = account;
  passwordOpen.value = true;
}

function onSaved(message: string) {
  notice.value = message;
  void queryCache.invalidateQueries({ key: ["admin", "users"] }).catch(() => {});
}
</script>

<template>
  <div>
    <PageHeader
      description="Tài khoản dùng để đăng nhập vào hệ thống, gồm cả tài khoản giảng viên và sinh viên."
      eyebrow="Quản trị"
      title="Tài khoản"
    >
      <template #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="startCreate" tone="primary">
          Thêm tài khoản
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="UsersRound"
      :subtitle="`${total} tài khoản${hasFilters ? ' phù hợp' : ''}`"
      title="Danh sách tài khoản"
    >
      <template #actions>
        <AppButton
          :loading="isLoading"
          :prepend-icon="RefreshCw"
          size="small"
          @click="refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7 lg:grid-cols-3">
        <AppTextField
          v-model="search"
          class="sm:col-span-2 lg:col-span-1"
          clearable
          hide-details
          label="Tìm tài khoản"
          maxlength="254"
          placeholder="Họ tên hoặc email"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="role"
          clearable
          hide-details
          :items="choices(ROLE_LABELS)"
          label="Vai trò"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(USER_STATUS_LABELS)"
          label="Trạng thái"
        />
      </div>

      <AppDataTable
        v-model:limit="limit"
        v-model:page="page"
        :headers="headers"
        :items="items"
        :total="total"
        :limit-options="[10, 20, 50, 100]"
        :loading="isLoading"
      >
        <template #item.full_name="{ item }">
          <div class="flex items-center gap-3 py-3">
            <VAvatar aria-hidden="true" class="bg-brand-50 text-brand-800" size="36">
              <span class="text-xs font-extrabold">{{ initials(item.full_name) }}</span>
            </VAvatar>
            <div class="min-w-0">
              <p class="text-ink truncate font-bold">{{ item.full_name }}</p>
              <p class="text-ink-mute truncate text-xs">{{ item.email }}</p>
            </div>
          </div>
        </template>

        <template #item.role="{ item }">
          <span class="text-ink-soft text-sm font-semibold">{{ ROLE_LABELS[item.role] }}</span>
        </template>

        <template #item.status="{ item }">
          <span
            class="border-line bg-card text-ink-soft inline-flex items-center gap-2 rounded-full border px-2.5 py-1 text-xs font-semibold"
          >
            <span
              aria-hidden="true"
              class="size-2 rounded-full"
              :class="USER_STATUS_DOT[item.status]"
            />
            {{ USER_STATUS_LABELS[item.status] }}
          </span>
        </template>

        <template #item.created_at="{ item }">
          <span class="text-ink-soft whitespace-nowrap">
            {{ dateFormat.format(new Date(item.created_at)) }}
          </span>
        </template>

        <template #item.actions="{ item }">
          <div class="flex justify-end gap-1">
            <AppButton
              :aria-label="`Xem chi tiết tài khoản ${item.full_name}`"
              :icon="Eye"
              size="small"
              @click="showDetail(item)"
              tone="text"
            />
            <AppButton
              :aria-label="`Sửa tài khoản ${item.full_name}`"
              :icon="Pencil"
              size="small"
              @click="startEdit(item)"
              tone="text"
            />
            <AppButton
              :aria-label="`Đặt lại mật khẩu cho ${item.full_name}`"
              :icon="RotateCcw"
              size="small"
              @click="startResetPassword(item)"
              tone="text"
            />
          </div>
        </template>

        <template #no-data="{ loading }">
          <ErrorState
            v-if="failure && !loading"
            description="Không tải được danh sách tài khoản."
            :title="failure"
            @retry="refetch()"
          />
          <EmptyState
            v-else
            :description="
              hasFilters
                ? 'Thử từ khóa hoặc bộ lọc khác.'
                : 'Tạo tài khoản đầu tiên bằng nút phía trên.'
            "
            :icon="UserCog"
            :loading="loading"
            :title="hasFilters ? 'Không có tài khoản phù hợp' : 'Chưa có tài khoản nào'"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <AccountFormDialog v-model="formOpen" :account="editing" @saved="onSaved" />
    <ResetPasswordDialog v-model="passwordOpen" :account="passwordTarget" @saved="onSaved" />
    <AccountDetailDialog v-model="detailOpen" :user-id="detailId" />

    <VSnackbar
      class="[&_.v-snackbar\_\_wrapper]:rounded-control"
      location="bottom end"
      :model-value="Boolean(notice)"
      :timeout="4000"
      @update:model-value="notice = ''"
    >
      {{ notice }}
    </VSnackbar>
  </div>
</template>
