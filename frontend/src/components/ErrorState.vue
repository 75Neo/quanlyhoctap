<script setup lang="ts">
import { CircleAlert } from "@lucide/vue";

withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    retryLabel?: string;
  }>(),
  {
    title: "Đã có lỗi xảy ra",
    description: "Không thể tải dữ liệu lúc này. Vui lòng thử lại.",
    retryLabel: "Thử lại",
  },
);

defineEmits<{ retry: [] }>();
</script>

<template>
  <div role="alert" class="flex flex-col items-center justify-center gap-3 px-6 py-12 text-center">
    <CircleAlert aria-hidden="true" class="size-10 text-error" />
    <p class="text-base font-semibold text-ink">{{ title }}</p>
    <p class="max-w-prose text-sm text-ink-soft">{{ description }}</p>
    <v-btn class="mt-1" color="primary" variant="flat" @click="$emit('retry')">
      {{ retryLabel }}
    </v-btn>
  </div>
</template>
