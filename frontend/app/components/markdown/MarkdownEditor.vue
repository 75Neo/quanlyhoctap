<script setup lang="ts">
import type { LucideIcon } from "@lucide/vue";
import {
  Bold,
  Code,
  Eye,
  Heading2,
  Italic,
  Link,
  List,
  ListOrdered,
  PenLine,
  Quote,
  Strikethrough,
} from "@lucide/vue";
import { nextTick, ref, useTemplateRef } from "vue";
import { VBtn } from "vuetify/components/VBtn";
import { VBtnToggle } from "vuetify/components/VBtnToggle";
import { VTextarea } from "vuetify/components/VTextarea";
import { VTooltip } from "vuetify/components/VTooltip";

import MarkdownContent from "@/components/markdown/MarkdownContent.vue";
import type { Rule } from "@/utils/form";

const model = defineModel<string>({ default: "" });
defineProps<{ label: string; rules?: Rule[]; maxLength?: number; hint?: string }>();

const mode = ref<"write" | "preview">("write");
const field = useTemplateRef<VTextarea>("field");

type Action = {
  label: string;
  icon: LucideIcon;
  apply: (text: string, lineStart: boolean) => Edit;
};
type Edit = { text: string; select: [number, number] };

const wrap =
  (before: string, after = before, placeholder = "văn bản") =>
  (text: string): Edit => {
    const body = text || placeholder;
    return {
      text: `${before}${body}${after}`,
      select: [before.length, before.length + body.length],
    };
  };
const prefix =
  (marker: (index: number) => string, placeholder: string) =>
  (text: string, lineStart: boolean): Edit => {
    const lines = (text || placeholder).split("\n");
    const result = lines.map((line, index) => `${marker(index)}${line}`).join("\n");
    const lead = lineStart ? "" : "\n";
    const from = lead.length + (text ? 0 : marker(0).length);
    return { text: lead + result, select: [from, lead.length + result.length] };
  };

const ACTIONS: Action[] = [
  { label: "In đậm", icon: Bold, apply: wrap("**") },
  { label: "In nghiêng", icon: Italic, apply: wrap("_") },
  { label: "Gạch ngang", icon: Strikethrough, apply: wrap("~~") },
  { label: "Tiêu đề", icon: Heading2, apply: prefix(() => "## ", "Tiêu đề") },
  { label: "Danh sách", icon: List, apply: prefix(() => "- ", "Mục") },
  { label: "Danh sách đánh số", icon: ListOrdered, apply: prefix((i) => `${i + 1}. `, "Mục") },
  { label: "Trích dẫn", icon: Quote, apply: prefix(() => "> ", "Trích dẫn") },
  { label: "Mã", icon: Code, apply: wrap("`", "`", "mã") },
  {
    label: "Liên kết",
    icon: Link,
    apply: (text) => {
      const body = text || "liên kết";
      return { text: `[${body}](https://)`, select: [body.length + 3, body.length + 11] };
    },
  },
];

async function run(action: Action) {
  const textarea = field.value?.$el.querySelector("textarea") as HTMLTextAreaElement | null;
  if (!textarea) return;
  const value = model.value ?? "";
  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const edit = action.apply(value.slice(start, end), start === 0 || value[start - 1] === "\n");
  model.value = value.slice(0, start) + edit.text + value.slice(end);
  await nextTick();
  textarea.focus();
  textarea.setSelectionRange(start + edit.select[0], start + edit.select[1]);
}

const TABS = [
  { value: "write", title: "Soạn thảo", icon: PenLine },
  { value: "preview", title: "Xem trước", icon: Eye },
] as const;
</script>

<template>
  <div class="mb-1">
    <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
      <VBtnToggle
        v-model="mode"
        :aria-label="`Chế độ ${label.toLowerCase()}`"
        class="border-line bg-canvas h-9 rounded-full border p-1"
        density="compact"
        mandatory
        variant="flat"
      >
        <VBtn
          v-for="tab in TABS"
          :key="tab.value"
          class="h-7 rounded-full px-3 text-xs font-bold tracking-normal normal-case"
          :class="
            mode === tab.value ? 'bg-card text-brand-800 shadow-sm' : 'text-ink-mute bg-transparent'
          "
          :value="tab.value"
        >
          <component :is="tab.icon" aria-hidden="true" class="mr-1.5" :size="14" />
          {{ tab.title }}
        </VBtn>
      </VBtnToggle>
      <div
        v-if="mode === 'write'"
        aria-label="Định dạng Markdown"
        class="flex flex-wrap items-center gap-0.5"
        role="toolbar"
      >
        <VTooltip v-for="action in ACTIONS" :key="action.label" location="top" :text="action.label">
          <template #activator="{ props: tooltip }">
            <VBtn
              v-bind="tooltip"
              :aria-label="action.label"
              class="text-ink-soft"
              density="comfortable"
              icon
              rounded="lg"
              size="small"
              variant="text"
              @click="run(action)"
            >
              <component :is="action.icon" aria-hidden="true" :size="16" :stroke-width="2" />
            </VBtn>
          </template>
        </VTooltip>
      </div>
    </div>

    <VTextarea
      v-show="mode === 'write'"
      ref="field"
      v-model="model"
      auto-grow
      class="[&_textarea]:font-mono [&_textarea]:text-[13px] [&_textarea]:leading-6"
      color="primary"
      :counter="maxLength"
      density="comfortable"
      :hint="hint ?? 'Hỗ trợ Markdown: **đậm**, _nghiêng_, - danh sách, [liên kết](https://…)'"
      :label="label"
      persistent-hint
      rounded="lg"
      rows="8"
      :rules="rules"
      variant="outlined"
    />
    <div
      v-if="mode === 'preview'"
      class="border-line bg-card min-h-52 rounded-lg border px-5 py-4"
      aria-live="polite"
    >
      <MarkdownContent v-if="model?.trim()" :source="model" />
      <p v-else class="text-ink-mute text-sm">Chưa có nội dung để xem trước.</p>
    </div>
  </div>
</template>
