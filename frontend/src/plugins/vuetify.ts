import { createVuetify } from "vuetify";
import { aliases as mdiSvgAliases, mdi as mdiSvgSet } from "vuetify/iconsets/mdi-svg";
import { vi } from "vuetify/locale";

/**
 * Single source of truth for the brand palette. Tailwind reads `primary` back
 * through `@theme inline` in `src/assets/theme/tokens.css`, so no hex value may be
 * written anywhere else in `src/`. Vuetify derives the `on-*` foregrounds itself.
 */
export const brandColors = {
  primary: "#2563EB",
  secondary: "#1D4ED8",
  info: "#0369A1",
  success: "#15803D",
  warning: "#B45309",
  error: "#DC2626",
} as const;

export const vuetify = createVuetify({
  locale: {
    locale: "vi",
    messages: { vi },
  },
  theme: {
    defaultTheme: "light",
    themes: {
      light: {
        colors: {
          background: "#f8fafc",
          surface: "#ffffff",
          ...brandColors,
        },
      },
    },
  },
  icons: {
    defaultSet: "mdi-svg",
    // `svg` is registered too because every alias in the mdi-svg set is `svg:<path>`.
    sets: { "mdi-svg": mdiSvgSet, svg: mdiSvgSet },
    aliases: { ...mdiSvgAliases },
  },
  defaults: {
    VBtn: { rounded: "lg" },
    VCard: { rounded: "lg" },
    VSelect: { variant: "outlined" },
    VTextField: { variant: "outlined" },
    VTextarea: { variant: "outlined" },
  },
});
