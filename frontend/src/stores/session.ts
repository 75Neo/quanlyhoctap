import { defineStore } from "pinia";
import { useQueryCache } from "@pinia/colada";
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
  const queryCache = useQueryCache();
  const user = ref<SessionUser | null>(null);
  /** Set once `/auth/me` has been asked, so the router guard runs it only once. */
  const restored = ref(false);

  const role = computed<Role | null>(() => user.value?.role ?? null);

  /** Prevent private admin data from surviving a change of signed-in user. */
  function clearPrivateCache() {
    queryCache.cancelQueries({ key: ["admin"] });
    for (const entry of queryCache.getEntries({ key: ["admin"] })) queryCache.remove(entry);
  }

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
    clearPrivateCache();
    user.value = await fetchUser();
    restored.value = true;
  }

  async function signOut(): Promise<void> {
    const { response } = await api.POST("/auth/logout");
    assertOk(response);
    clear();
  }

  function clear(): void {
    clearPrivateCache();
    user.value = null;
  }

  return { user, role, restored, restore, signIn, signOut, clear };
});
