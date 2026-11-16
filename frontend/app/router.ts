import { useTitle } from "@vueuse/core";
import { createRouter, createWebHistory } from "vue-router";
import { routes, handleHotUpdate } from "vue-router/auto-routes";

import { HOME_ROUTE } from "#shared/types/role";
import { useSessionStore } from "@/stores/session";

const APP_NAME = "Hệ thống quản lý học tập";
const SIGN_IN_ROUTE = "/login";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.beforeEach(async (to) => {
  if (to.path === "/reset-password") return true;

  const session = useSessionStore();
  if (!session.restored) await session.restore();

  if (to.meta.public) return session.user ? HOME_ROUTE : true;
  if (!session.user) return { path: SIGN_IN_ROUTE, query: { redirect: to.fullPath } };
  if (session.isLocked) return to.path === HOME_ROUTE ? true : HOME_ROUTE;

  const roles = to.meta.roles;
  if (roles && !roles.includes(session.user.role)) return HOME_ROUTE;
  return true;
});

const title = useTitle(APP_NAME);
router.afterEach((to) => {
  title.value = to.meta.title ? `${to.meta.title} · ${APP_NAME}` : APP_NAME;
});

if (import.meta.hot) handleHotUpdate(router);

export default router;
