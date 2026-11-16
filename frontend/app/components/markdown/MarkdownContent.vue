<script setup lang="ts">
import { Markdown } from "@comark/vue";

import MarkdownLink from "@/components/markdown/MarkdownLink.vue";
import { MARKDOWN_OPTIONS, MARKDOWN_PLUGINS } from "@/utils/markdown";

defineProps<{ source: string }>();

const components = { a: MarkdownLink };
</script>

<template>
  <div
    class="text-ink-soft [&_a]:text-brand-700 [&_a]:decoration-brand-300 hover:[&_a]:decoration-brand-700 [&_blockquote]:border-brand-300 [&_blockquote]:bg-brand-50 [&_blockquote]:text-ink [&_code]:bg-canvas [&_code]:text-ink [&_del]:text-ink-mute [&_h1]:text-ink [&_h2]:text-ink [&_h3]:text-ink [&_h4]:text-ink [&_hr]:border-line [&_pre]:bg-canvas [&_strong]:text-ink [&_td]:border-line [&_th]:border-line [&_th]:bg-canvas [&_th]:text-ink text-[15px] leading-7 break-words [&_.comark-content>*:first-child]:mt-0 [&_.comark-content>*:last-child]:mb-0 [&_a]:font-semibold [&_a]:underline [&_a]:underline-offset-2 [&_blockquote]:mx-0 [&_blockquote]:my-4 [&_blockquote]:rounded-r-xl [&_blockquote]:border-l-4 [&_blockquote]:px-4 [&_blockquote]:py-2 [&_code]:rounded-md [&_code]:px-1.5 [&_code]:py-0.5 [&_code]:text-[13px] [&_h1]:mt-6 [&_h1]:mb-3 [&_h1]:text-2xl [&_h1]:font-extrabold [&_h1]:tracking-tight [&_h2]:mt-6 [&_h2]:mb-2 [&_h2]:text-xl [&_h2]:font-extrabold [&_h2]:tracking-tight [&_h3]:mt-5 [&_h3]:mb-2 [&_h3]:text-lg [&_h3]:font-bold [&_h4]:mt-4 [&_h4]:mb-1 [&_h4]:font-bold [&_hr]:my-6 [&_li]:my-1 [&_ol]:my-3 [&_ol]:list-decimal [&_ol]:pl-6 [&_p]:my-3 [&_pre]:my-4 [&_pre]:overflow-x-auto [&_pre]:rounded-xl [&_pre]:p-4 [&_pre_code]:bg-transparent [&_pre_code]:p-0 [&_strong]:font-bold [&_table]:my-4 [&_table]:w-full [&_table]:border-collapse [&_table]:text-sm [&_td]:border [&_td]:px-3 [&_td]:py-2 [&_th]:border [&_th]:px-3 [&_th]:py-2 [&_th]:text-left [&_th]:font-bold [&_ul]:my-3 [&_ul]:list-disc [&_ul]:pl-6"
  >
    <Suspense>
      <Markdown
        :components="components"
        :options="MARKDOWN_OPTIONS"
        :plugins="MARKDOWN_PLUGINS"
        :value="source"
      />
      <template #fallback>
        <p class="whitespace-pre-line">{{ source }}</p>
      </template>
    </Suspense>
  </div>
</template>
