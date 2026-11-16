<script setup lang="ts">
import { GraduationCap, Megaphone, School } from "@lucide/vue";
import { VAvatar } from "vuetify/components/VAvatar";
import { VBadge } from "vuetify/components/VBadge";

import type { NotificationType } from "#shared/types/notification";

withDefaults(defineProps<{ type: NotificationType; unread?: boolean; size?: "md" | "lg" }>(), {
  unread: false,
  size: "md",
});

const META = {
  CLASS: { icon: School, tone: "bg-brand-50 text-brand-700" },
  ACADEMIC: { icon: GraduationCap, tone: "bg-sky-50 text-sky-700" },
  GENERAL: { icon: Megaphone, tone: "bg-amber-50 text-amber-700" },
} satisfies Record<NotificationType, { icon: unknown; tone: string }>;
</script>

<template>
  <VBadge aria-hidden="true" color="primary" dot location="top end" :model-value="unread">
    <VAvatar
      :class="[META[type].tone, size === 'lg' ? 'rounded-2xl' : 'rounded-xl']"
      :size="size === 'lg' ? 56 : 44"
    >
      <component :is="META[type].icon" :size="size === 'lg' ? 24 : 19" :stroke-width="1.8" />
    </VAvatar>
  </VBadge>
</template>
