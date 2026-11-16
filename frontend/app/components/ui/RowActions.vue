<script setup lang="ts">
import { Pencil, Trash2 } from "@lucide/vue";

import AppButton from "@/components/ui/AppButton.vue";

withDefaults(
  defineProps<{ name: string; edit?: boolean; remove?: boolean; removeLabel?: string }>(),
  {
    edit: true,
    remove: true,
    removeLabel: "Xoá",
  },
);
defineEmits<{ edit: []; remove: [] }>();
</script>

<template>
  <div class="flex justify-end gap-1">
    <slot />
    <AppButton
      v-if="edit"
      :aria-label="`Sửa ${name}`"
      :icon="Pencil"
      size="small"
      @click="$emit('edit')"
      tone="text"
    />
    <AppButton
      v-if="remove"
      :aria-label="`${removeLabel} ${name}`"
      :icon="Trash2"
      size="small"
      @click="$emit('remove')"
      tone="danger"
    />
  </div>
</template>
