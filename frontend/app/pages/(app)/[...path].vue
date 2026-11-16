<script setup lang="ts">
import { SearchX } from "@lucide/vue";
import { VCard } from "vuetify/components/VCard";

import { HOME_ROUTE } from "#shared/types/role";
import EmptyState from "@/components/EmptyState.vue";
import AppButton from "@/components/ui/AppButton.vue";

definePage({ meta: { title: "Không tìm thấy trang" } });
</script>

<template>
  <VCard class="border-line bg-card rounded-3xl border" variant="flat">
    <EmptyState
      description="Đường dẫn bạn truy cập không tồn tại. Kiểm tra lại hoặc quay về trang tổng quan."
      :icon="SearchX"
      title="Không tìm thấy trang"
    >
      <template #action>
        <AppButton :to="HOME_ROUTE" tone="primary">Về trang tổng quan</AppButton>
      </template>
    </EmptyState>
  </VCard>
</template>
