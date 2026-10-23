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
  <div role="alert" class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center">
    <span class="mb-2 grid size-17 place-items-center rounded-[22px] bg-[#fdf1ed]"
      ><CircleAlert aria-hidden="true" :size="28" :stroke-width="1.5" class="text-error"
    /></span>
    <p class="text-base font-extrabold tracking-tight text-ink">{{ title }}</p>
    <p class="max-w-prose text-[13px] leading-6 text-ink-soft">{{ description }}</p>
    <v-btn class="mt-1" color="primary" variant="flat" @click="$emit('retry')">
      {{ retryLabel }}
    </v-btn>
  </div>
</template>
