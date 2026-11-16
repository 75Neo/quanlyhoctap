<script setup lang="ts">
import { Bell } from "@lucide/vue";
import { computed } from "vue";
import { VBadge } from "vuetify/components/VBadge";

import AppButton from "@/components/ui/AppButton.vue";
import { useUnreadCount } from "@/composables/useUnreadCount";

const unread = useUnreadCount();
const label = computed(() =>
  unread.value > 0 ? `Thông báo, ${unread.value} chưa đọc` : "Thông báo, không có tin mới",
);
</script>

<template>
  <AppButton :aria-label="label" icon to="/notifications" tone="text">
    <VBadge
      color="error"
      :content="unread > 99 ? '99+' : unread"
      :model-value="unread > 0"
      offset-x="-2"
      offset-y="-2"
    >
      <Bell aria-hidden="true" :size="20" :stroke-width="1.8" />
    </VBadge>
  </AppButton>
</template>
