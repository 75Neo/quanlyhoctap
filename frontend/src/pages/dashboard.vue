<script setup lang="ts">
import { LayoutDashboard } from "@lucide/vue";
import { computed } from "vue";
import EmptyState from "@/components/EmptyState.vue";
import PageHeader from "@/components/PageHeader.vue";
import { useSessionStore } from "@/stores/session";
import { ROLE_LABELS } from "@/types/role";

definePage({ meta: { title: "Tổng quan" } });

const session = useSessionStore();

const description = computed(
  () =>
    `Đang xem với vai trò ${ROLE_LABELS[session.role]}. Đổi vai trò ở góc phải để xem menu của vai trò khác.`,
);
</script>

<template>
  <div>
    <PageHeader :description="description" title="Tổng quan" />

    <v-card>
      <EmptyState
        :icon="LayoutDashboard"
        title="Chưa có số liệu tổng quan"
        description="Trang này sẽ tổng hợp số liệu theo vai trò ngay khi backend cung cấp các endpoint thống kê."
      />
    </v-card>
  </div>
</template>
