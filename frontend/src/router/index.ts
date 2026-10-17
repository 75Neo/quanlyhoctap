import { createRouter, createWebHistory } from "vue-router";
import { routes, handleHotUpdate } from "vue-router/auto-routes";

const APP_NAME = "Hệ thống quản lý học tập";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.afterEach((to) => {
  const title = to.meta.title;
  document.title = typeof title === "string" ? `${title} · ${APP_NAME}` : APP_NAME;
});

if (import.meta.hot) handleHotUpdate(router);

export default router;
