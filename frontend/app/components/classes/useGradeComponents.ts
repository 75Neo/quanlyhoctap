import { computed, toValue, type MaybeRefOrGetter } from "vue";

import { useFullList } from "@/composables/useFullList";
import { api } from "@/utils/api";
import { MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";

export function useGradeComponents(classId: MaybeRefOrGetter<string>) {
  const list = useFullList(
    () => ["grade-components", toValue(classId)],
    (page) =>
      unwrap(
        api.GET("/grade-components", {
          params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: toValue(classId) } },
        }),
      ),
  );
  const items = computed(() =>
    [...list.items.value].sort((a, b) => a.display_order - b.display_order),
  );
  return { ...list, items };
}

export function useClassGrades(classId: MaybeRefOrGetter<string>) {
  return useFullList(
    () => ["grades", toValue(classId)],
    (page) =>
      unwrap(
        api.GET("/grades", {
          params: { query: { page, limit: MAX_PAGE_SIZE, course_class_id: toValue(classId) } },
        }),
      ),
  );
}
