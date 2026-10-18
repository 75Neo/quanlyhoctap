import { defineStore } from "pinia";
import { computed, ref } from "vue";
import { api } from "@/api/client";
import { ApiError, assertOk } from "@/api/errors";
import type { components } from "@/api/schema";
import type { Role } from "@/types/role";

export type SessionUser = components["schemas"]["UserResponse"];

const SIGN_IN_MESSAGES = {
  401: "Email hoặc mật khẩu không đúng.",
  503: "Máy chủ xác thực tạm thời không phản hồi. Vui lòng thử lại sau.",
};

export const useSessionStore = defineStore("session", () => {
  const user = ref<SessionUser | null>(null);
  /** Set once `/auth/me` has been asked, so the router guard runs it only once. */
  const restored = ref(false);

  const role = computed<Role | null>(() => user.value?.role ?? null);

  async function fetchUser(): Promise<SessionUser> {
    const { data, response } = await api.GET("/auth/me");
    assertOk(response);
    if (!data) throw new ApiError("Không đọc được thông tin tài khoản.", response.status);
    return data;
  }

  /** Used by the router guard, which has nowhere to show an error and must not throw. */
  async function restore(): Promise<void> {
    try {
      user.value = await fetchUser();
    } catch {
      user.value = null;
    }
    restored.value = true;
  }

  async function signIn(email: string, password: string): Promise<void> {
    const { response } = await api.POST("/auth/login", { body: { email, password } });
    assertOk(response, SIGN_IN_MESSAGES);
    user.value = await fetchUser();
    restored.value = true;
  }

  async function signOut(): Promise<void> {
    try {
      const { response } = await api.POST("/auth/logout");
      assertOk(response);
    } catch {
      // The local session is dropped even when the server could not be reached.
    }
    user.value = null;
  }

  function clear(): void {
    user.value = null;
  }

  return { user, role, restored, restore, signIn, signOut, clear };
});
