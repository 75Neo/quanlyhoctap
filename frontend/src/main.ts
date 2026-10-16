import { createPinia } from "pinia";
import { PiniaColada } from "@pinia/colada";
import { createApp } from "vue";
// Vuetify's stylesheet is imported first so its cascade layers are declared
// before Tailwind's (see `src/assets/main.css`).
import "vuetify/styles";
import App from "./App.vue";
import { vuetify } from "./plugins/vuetify";
import router from "./router";

import "./assets/main.css";

const app = createApp(App);

app.use(createPinia());
app.use(PiniaColada);
app.use(vuetify);
app.use(router);

app.mount("#app");
