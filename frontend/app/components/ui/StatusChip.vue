<script setup lang="ts">
import type { StatusMeta, StatusTone } from "#shared/types/status";

defineProps<{ status: StatusMeta | undefined }>();

const DOT: Record<StatusTone, string> = {
  success: "bg-success",
  warning: "bg-warning",
  error: "bg-error",
  info: "bg-info",
  neutral: "bg-ink-mute",
};
</script>

<template>
  <span
    v-if="status"
    class="border-line bg-card text-ink-soft inline-flex items-center gap-2 rounded-full border px-2.5 py-1 text-xs font-semibold whitespace-nowrap"
  >
    <span aria-hidden="true" class="size-2 rounded-full" :class="DOT[status.tone]" />
    {{ status.label }}
  </span>
  <span v-else class="text-ink-mute">—</span>
</template>
