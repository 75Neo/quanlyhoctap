<script setup lang="ts">
import AppButton from "@/components/ui/AppButton.vue";
import { CircleAlert, RefreshCw } from "@lucide/vue";

withDefaults(defineProps<{ title?: string; description?: string; retryLabel?: string }>(), {
  title: "Đã có lỗi xảy ra",
  description: "Không thể tải dữ liệu lúc này. Vui lòng thử lại.",
  retryLabel: "Thử lại",
});

defineEmits<{ retry: [] }>();
</script>

<template>
  <div role="alert" class="flex flex-col items-center justify-center gap-3 px-6 py-16 text-center">
    <span class="mb-2 grid size-16 place-items-center rounded-3xl bg-error/10 text-error">
      <CircleAlert aria-hidden="true" :size="28" :stroke-width="1.5" />
    </span>
    <p class="text-base font-extrabold tracking-tight text-ink">{{ title }}</p>
    <p class="max-w-prose text-sm leading-6 text-ink-soft">{{ description }}</p>
    <AppButton class="mt-2" :prepend-icon="RefreshCw" @click="$emit('retry')" tone="primary">
      {{ retryLabel }}
    </AppButton>
  </div>
</template>
