<script setup lang="ts">
import { SearchX } from "@lucide/vue";
import EmptyState from "@/components/EmptyState.vue";
import PageHeader from "@/components/PageHeader.vue";
import { HOME_ROUTE } from "@/types/role";

definePage({ meta: { title: "Không tìm thấy trang" } });
</script>

<template>
  <PageHeader description="Đường dẫn bạn truy cập không tồn tại." title="Không tìm thấy trang" />

  <EmptyState
    description="Kiểm tra lại đường dẫn hoặc quay về trang tổng quan."
    :icon="SearchX"
    title="404"
  >
    <template #action>
      <v-btn :to="HOME_ROUTE" color="primary" variant="flat">Về trang tổng quan</v-btn>
    </template>
  </EmptyState>
</template>
