import { useQuery } from "@pinia/colada";
import { useIntervalFn } from "@vueuse/core";
import { computed } from "vue";

import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { unwrap } from "@/utils/api-errors";

export function useUnreadCount() {
  const session = useSessionStore();
  const enabled = computed(() => Boolean(session.user) && !session.isLocked);
  const query = useQuery({
    key: ["notifications", "unread-count"],
    staleTime: 30_000,
    enabled: () => enabled.value,
    query: async () => (await unwrap(api.GET("/notifications/unread-count"))).unread_count ?? 0,
  });
  useIntervalFn(() => {
    if (enabled.value) void query.refetch();
  }, 60_000);
  return computed(() => query.data.value ?? 0);
}
