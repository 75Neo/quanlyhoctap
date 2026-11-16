import { useQuery } from "@pinia/colada";
import { computed, toValue, type MaybeRefOrGetter } from "vue";

import { describeFailure, fetchAll, type PageResult } from "@/utils/api-errors";

export function useFullList<T>(
  key: () => unknown[],
  load: (page: number) => Promise<PageResult<T>>,
  enabled: MaybeRefOrGetter<boolean> = true,
) {
  const query = useQuery({
    key: () => key() as string[],
    staleTime: 30_000,
    enabled: () => toValue(enabled),
    query: () => fetchAll(load),
  });
  const items = computed<T[]>(() => query.data.value ?? []);
  const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
  return { items, failure, isLoading: query.isLoading, refetch: query.refetch };
}
