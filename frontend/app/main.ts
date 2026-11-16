import { PiniaColada } from "@pinia/colada";
import { createPinia } from "pinia";
import { createApp } from "vue";
import { createVuetify } from "vuetify";
import * as components from "vuetify/components";
import * as directives from "vuetify/directives";
import { vi } from "vuetify/locale";
import "vuetify/styles";

import { HOME_ROUTE } from "#shared/types/role";

import App from "./app.vue";
import router from "./router";
import { useSessionStore } from "./stores/session";
import { onAccountLocked } from "./utils/api";

import "./assets/main.css";

const app = createApp(App);

app.use(createPinia());
app.use(PiniaColada);
app.use(
  createVuetify({
    components,
    directives,
    theme: false,
    locale: { locale: "vi", messages: { vi } },
  }),
);
app.use(router);

onAccountLocked(async () => {
  await useSessionStore().restore();
  await router.push(HOME_ROUTE);
});

app.mount("#app");
