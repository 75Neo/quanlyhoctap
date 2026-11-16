import { useQuery } from "@pinia/colada";
import { computed } from "vue";

import type { CourseClass } from "#shared/types/scheduling";
import { useSessionStore } from "@/stores/session";
import { api } from "@/utils/api";
import { describeFailure, fetchAll, MAX_PAGE_SIZE, unwrap } from "@/utils/api-errors";

export function useMyClasses() {
  const session = useSessionStore();
  const query = useQuery({
    key: () => ["teaching", "classes", session.user?.id ?? ""],
    staleTime: 60_000,
    enabled: () => session.role === "LECTURER",
    query: async () => {
      const lecturerId = session.user!.id;
      const assignments = await fetchAll((page) =>
        unwrap(
          api.GET("/teaching-assignments", {
            params: { query: { page, limit: MAX_PAGE_SIZE, lecturer_id: lecturerId } },
          }),
        ),
      );
      return Promise.all(
        assignments.map((item) =>
          unwrap(
            api.GET("/course-classes/{id}", { params: { path: { id: item.course_class_id } } }),
          ),
        ),
      );
    },
  });
  const items = computed<CourseClass[]>(() =>
    [...(query.data.value ?? [])].sort((a, b) => b.created_at.localeCompare(a.created_at)),
  );
  const failure = computed(() => (query.error.value ? describeFailure(query.error.value) : null));
  return { items, failure, isLoading: query.isLoading, refetch: query.refetch };
}
