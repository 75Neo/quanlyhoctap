import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import vuetify from "vite-plugin-vuetify";
import vueDevTools from "vite-plugin-vue-devtools";
import VueRouter from "vue-router/vite";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [
    VueRouter(),
    vue(),
    // `vite-plugin-vuetify` asserts that it is registered after `@vitejs/plugin-vue`.
    vuetify(),
    vueDevTools(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
});
