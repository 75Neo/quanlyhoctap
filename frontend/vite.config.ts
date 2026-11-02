import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import vueDevTools from "vite-plugin-vue-devtools";
import VueRouter from "vue-router/vite";
import tailwindcss from "@tailwindcss/vite";
import { fontless } from "fontless";

export default defineConfig({
  plugins: [
    VueRouter({ routesFolder: "app/pages" }),
    vue(),
    vueDevTools(),
    tailwindcss(),
    fontless({
      providers: { google: false },
      priority: ["fontsource"],
      families: [
        {
          name: "Nunito Sans",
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
