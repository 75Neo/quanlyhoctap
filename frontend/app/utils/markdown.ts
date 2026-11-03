import breaks from "@comark/vue/plugins/breaks";
import security from "@comark/vue/plugins/security";

/**
 * Notifications are authored by staff and read by everyone, so the parser runs without
 * Comark's default plugins: raw HTML stays text, `::component` blocks stay text, and the
 * security plugin keeps only plain prose tags and http(s)/mailto links.
 */
export const MARKDOWN_OPTIONS = { registerDefaultPlugins: false, headingIds: false } as const;

export const MARKDOWN_PLUGINS = [
  breaks(),
  security({
    allowedTags: [
      "p",
      "br",
      "h1",
      "h2",
      "h3",
      "h4",
      "h5",
      "h6",
      "strong",
      "em",
      "del",
      "a",
      "ul",
      "ol",
      "li",
      "blockquote",
      "code",
      "pre",
      "hr",
      "table",
      "thead",
      "tbody",
      "tr",
      "th",
      "td",
    ],
    allowedProtocols: ["http", "https", "mailto"],
    allowDataImages: false,
  }),
];

export function markdownToText(source: string): string {
  return source
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/<[^>]*>/g, " ")
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/^\s{0,3}(#{1,6}|>|[-*+]|\d+[.)])\s+/gm, "")
    .replace(/^\s*\|?[\s:|-]+\|[\s:|-]*$/gm, "")
    .replace(/[*_~`|]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}
