import { createPinia } from "pinia";
import { PiniaColada } from "@pinia/colada";
import { createApp } from "vue";
// Imported before main.css so Vuetify's cascade layers are declared first.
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
