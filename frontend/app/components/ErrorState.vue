<script setup lang="ts">
import { CircleAlert, RefreshCw } from "@lucide/vue";

import AppButton from "@/components/ui/AppButton.vue";

withDefaults(defineProps<{ title?: string; description?: string; retryLabel?: string }>(), {
  title: "Đã có lỗi xảy ra",
  description: "Không thể tải dữ liệu lúc này. Vui lòng thử lại.",
  retryLabel: "Thử lại",
});

defineEmits<{ retry: [] }>();
</script>

<template>
  <div role="alert" class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center">
    <span class="bg-error/10 text-error mb-2 grid size-16 place-items-center rounded-3xl">
      <CircleAlert aria-hidden="true" :size="28" :stroke-width="1.5" />
    </span>
    <p class="text-ink text-base font-extrabold tracking-tight">{{ title }}</p>
    <p class="text-ink-soft max-w-prose text-sm leading-6">{{ description }}</p>
    <AppButton class="mt-2" :prepend-icon="RefreshCw" @click="$emit('retry')" tone="primary">
      {{ retryLabel }}
    </AppButton>
  </div>
</template>
