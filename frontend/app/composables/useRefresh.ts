import { useQueryCache } from "@pinia/colada";

import { useNoticeStore } from "@/stores/notice";

export function useRefresh(...prefixes: string[][]) {
  const queryCache = useQueryCache();
  const notice = useNoticeStore();

  return (message?: string) => {
    if (message) notice.show(message);
    for (const key of prefixes) void queryCache.invalidateQueries({ key }).catch(() => {});
  };
}
