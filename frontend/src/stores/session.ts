import { defineStore } from "pinia";
import { ref } from "vue";
import type { Role } from "@/types/role";

export const useSessionStore = defineStore("session", () => {
  // Temporary: becomes the signed-in user once the login form calls GET /auth/me.
  const role = ref<Role>("STUDENT");

  function setRole(next: Role) {
    role.value = next;
  }

  return { role, setRole };
});
