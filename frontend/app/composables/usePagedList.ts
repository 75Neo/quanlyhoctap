import { useQuery } from "@pinia/colada";
import { computed, ref, toValue, watch, type MaybeRefOrGetter } from "vue";

import { describeFailure, type PageResult } from "@/utils/api-errors";

interface PagedListOptions<T, F> {
  key: string[];
  filters?: () => F;
  load: (params: { page: number; limit: number } & F) => Promise<PageResult<T>>;
  limit?: number;
  enabled?: MaybeRefOrGetter<boolean>;
}

export function usePagedList<T, F extends object = Record<never, never>>(
  options: PagedListOptions<T, F>,
) {
  const page = ref(1);
  const limit = ref(options.limit ?? 20);
  const filters = computed(() => options.filters?.() ?? ({} as F));

  watch(
    () => JSON.stringify(filters.value),
    () => {
      page.value = 1;
    },
  );

  const query = useQuery({
    key: () => [...options.key, "page", page.value, limit.value, JSON.stringify(filters.value)],
    staleTime: 30_000,
    enabled: () => toValue(options.enabled ?? true),
    placeholderData: (previous: PageResult<T> | undefined) => previous,
    query: () => options.load({ page: page.value, limit: limit.value, ...filters.value }),
  });

  const items = computed<T[]>(() => query.data.value?.items ?? []);
  const total = computed(() => query.data.value?.total ?? 0);
  const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));

  return {
    page,
    limit,
    items,
    total,
    failure,
    isLoading: query.isLoading,
    refetch: query.refetch,
  };
}
