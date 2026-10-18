import { createRouter, createWebHistory } from "vue-router";
import { routes, handleHotUpdate } from "vue-router/auto-routes";
import { useSessionStore } from "@/stores/session";
import { HOME_ROUTE } from "@/types/role";

const APP_NAME = "Hệ thống quản lý học tập";
const SIGN_IN_ROUTE = "/login";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

/**
 * Every route needs a session unless the page opts out with
 * `definePage({ meta: { public: true } })`, so a new page is protected by default.
 */
router.beforeEach(async (to) => {
  const session = useSessionStore();
  if (!session.restored) await session.restore();

  if (!to.meta.public) {
    return session.user ? true : { path: SIGN_IN_ROUTE, query: { redirect: to.fullPath } };
  }

  return session.user ? HOME_ROUTE : true;
});

router.afterEach((to) => {
  const title = to.meta.title;
  document.title = typeof title === "string" ? `${title} · ${APP_NAME}` : APP_NAME;
});

if (import.meta.hot) handleHotUpdate(router);

export default router;
