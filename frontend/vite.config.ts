import { fileURLToPath, URL } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import vue from "@vitejs/plugin-vue";
import { fontless } from "fontless";
import { defineConfig } from "vite";
import vueDevTools from "vite-plugin-vue-devtools";
import VueRouter from "vue-router/vite";

export default defineConfig({
  plugins: [
    VueRouter({
      routesFolder: "app/pages",
      caseSensitive: true,
      beforeWriteFiles(root) {
        for (const route of root) {
          if (route.isPassThrough && route.name === "/(auth)") {
            route.addToMeta({ public: true });
          }
        }
      },
    }),
    vue(),
    vueDevTools(),
    tailwindcss(),
    fontless({
      providers: { google: false },
      priority: ["fontsource"],
      families: [
        {
          name: "Inter",
          provider: "fontsource",
          weights: [400, 500, 600, 700, 800],
          styles: ["normal"],
          subsets: ["vietnamese", "latin"],
          preload: true,
        },
      ],
    }),
  ],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./app", import.meta.url)),
      "~": fileURLToPath(new URL("./app", import.meta.url)),
      "#shared": fileURLToPath(new URL("./shared", import.meta.url)),
    },
  },
});
