import { createEventHook } from "@vueuse/core";
import createClient from "openapi-fetch";

import type { paths } from "#shared/types/api";

export const api = createClient<paths>({
  baseUrl: import.meta.env.VITE_API_URL || "http://localhost:8000",
  credentials: "include",
});

export const ACCOUNT_LOCKED_DETAIL = "Account locked";

const accountLocked = createEventHook<void>();
export const onAccountLocked = accountLocked.on;

api.use({
  async onResponse({ response }) {
    if (response.status !== 403) return;
    const body: unknown = await response
      .clone()
      .json()
      .catch(() => null);
    if (
      typeof body === "object" &&
      body !== null &&
      "detail" in body &&
      body.detail === ACCOUNT_LOCKED_DETAIL
    ) {
      void accountLocked.trigger();
    }
  },
});
