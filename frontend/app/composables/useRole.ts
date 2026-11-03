import { computed } from "vue";
import { useSessionStore } from "@/stores/session";
import type { Role } from "#shared/types/role";

export function useRole() {
  const session = useSessionStore();
  const is = (...roles: Role[]) => computed(() => !!session.role && roles.includes(session.role));
  return {
    session,
    isAffairs: is("ACADEMIC_AFFAIRS"),
    isAdmin: is("ADMIN"),
    isLecturer: is("LECTURER"),
    isStudent: is("STUDENT"),
  };
}
