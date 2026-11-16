import { useQuery } from "@pinia/colada";
import { computed, toValue, type MaybeRefOrGetter } from "vue";

import type { RosterStudent } from "#shared/types/scheduling";
import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";

export const ROSTER_MESSAGES = {
  403: "Bạn không phụ trách lớp học phần này.",
  404: "Không tìm thấy lớp học phần.",
};

export function useRoster(classId: MaybeRefOrGetter<string>) {
  const query = useQuery({
    key: () => ["roster", toValue(classId)],
    staleTime: 30_000,
    query: () =>
      unwrap(
        api.GET("/course-classes/{course_class_id}/students", {
          params: { path: { course_class_id: toValue(classId) } },
        }),
        ROSTER_MESSAGES,
      ),
  });
  const items = computed<RosterStudent[]>(() => query.data.value ?? []);
  const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
  return { items, failure, isLoading: query.isLoading, refetch: query.refetch };
}
