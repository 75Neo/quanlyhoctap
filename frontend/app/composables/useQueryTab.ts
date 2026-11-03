import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

export function useQueryTab(values: string[], fallback = values[0] ?? "") {
  const route = useRoute();
  const router = useRouter();
  return computed({
    get: () => {
      const value = route.query.tab;
      return typeof value === "string" && values.includes(value) ? value : fallback;
    },
    set: (tab: string) => {
      void router.replace({ query: { ...route.query, tab } });
    },
  });
}
