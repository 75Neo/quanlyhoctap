<script setup lang="ts">
import { Construction } from "@lucide/vue";
import { useRoute } from "vue-router";
import EmptyState from "@/components/EmptyState.vue";
import PageHeader from "@/components/PageHeader.vue";
import { HOME_ROUTE } from "@/types/role";

definePage({ meta: { title: "Trang chưa dựng" } });

const route = useRoute();
</script>

<template>
  <PageHeader
    description="Đường dẫn này đã có trong cấu trúc điều hướng nhưng trang tương ứng chưa được dựng."
    title="Trang chưa được dựng"
  />

  <EmptyState
    :description="`Chưa có API nào để gọi cho ${route.path}, nên trang này sẽ được tạo cùng với module phụ trách nó.`"
    :icon="Construction"
    title="Đang chờ backend"
  >
    <template #action>
      <v-btn :to="HOME_ROUTE" color="primary" variant="flat">Về trang tổng quan</v-btn>
    </template>
  </EmptyState>
</template>
