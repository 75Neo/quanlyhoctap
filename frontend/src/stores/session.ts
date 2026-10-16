import { defineStore } from "pinia";
import { ref } from "vue";
import type { Role } from "@/types/role";

/**
 * Placeholder session.
 *
 * The backend auth module (login / logout / change password backed by Redis
 * sessions) exists, but its HTTP router is still empty, so there is nothing to
 * populate a real session from yet. Until then `role` is a plain UI switch that
 * lets the shell be reviewed for all four roles.
 *
 * When `GET /api/auth/me` lands, replace the body of this store with the real
 * authenticated user and drop the role picker in `UserMenu.vue`. No other file
 * has to change, because every consumer only reads `role` from here.
 */
export const useSessionStore = defineStore("session", () => {
  const role = ref<Role>("STUDENT");

  function setRole(next: Role) {
    role.value = next;
  }

  return { role, setRole };
});
