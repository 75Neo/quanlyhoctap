import { PiniaColada } from "@pinia/colada";
import { createPinia } from "pinia";
import { createApp } from "vue";
import { createVuetify } from "vuetify";
import { vi } from "vuetify/locale";
import "vuetify/styles";
import App from "./app.vue";
import router from "./router";
import { useSessionStore } from "./stores/session";
import { onAccountLocked } from "./utils/api";
import { HOME_ROUTE } from "#shared/types/role";

import "./assets/main.css";

const app = createApp(App);

app.use(createPinia());
app.use(PiniaColada);
app.use(createVuetify({ theme: false, locale: { locale: "vi", messages: { vi } } }));
app.use(router);

onAccountLocked(async () => {
  await useSessionStore().restore();
  await router.push(HOME_ROUTE);
});

app.mount("#app");
