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
 * `meta.roles` narrows it further; the API enforces the same rule.
 */
router.beforeEach(async (to) => {
  if (to.path === "/reset-password") return true;
  const session = useSessionStore();
  if (!session.restored) await session.restore();

  if (to.meta.public) return session.user ? HOME_ROUTE : true;

  if (!session.user) {
    return { path: SIGN_IN_ROUTE, query: { redirect: to.fullPath } };
  }

  const roles = to.meta.roles;
  if (Array.isArray(roles) && !roles.includes(session.user.role)) return HOME_ROUTE;

  return true;
});

router.afterEach((to) => {
  const title = to.meta.title;
  document.title = typeof title === "string" ? `${title} · ${APP_NAME}` : APP_NAME;
});

if (import.meta.hot) handleHotUpdate(router);

export default router;
