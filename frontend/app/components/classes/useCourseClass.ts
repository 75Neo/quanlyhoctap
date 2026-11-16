import { useQuery } from "@pinia/colada";
import { computed, toValue, type MaybeRefOrGetter } from "vue";

import { api } from "@/utils/api";
import { describeFailure, unwrap } from "@/utils/api-errors";

export function useCourseClass(id: MaybeRefOrGetter<string>) {
  const query = useQuery({
    key: () => ["course-classes", toValue(id)],
    query: () =>
      unwrap(api.GET("/course-classes/{id}", { params: { path: { id: toValue(id) } } }), {
        404: "Không tìm thấy lớp học phần.",
      }),
  });
  const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
  return { data: query.data, failure, isLoading: query.isLoading, refetch: query.refetch };
}
