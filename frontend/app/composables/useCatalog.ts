import { useQuery } from "@pinia/colada";
import { computed, toValue, type MaybeRefOrGetter } from "vue";

import type { AcademicYear, Course, Curriculum, Semester } from "#shared/types/academic";
import type { RegistrationPeriod } from "#shared/types/enrollment";
import { lecturerLabel, type LecturerProfile, type StudentProfile } from "#shared/types/people";
import type { CourseClass, LessonPeriod, Room } from "#shared/types/scheduling";
import type { User } from "#shared/types/user";
import { api } from "@/utils/api";
import { fetchAll, MAX_PAGE_SIZE, unwrap, type PageResult } from "@/utils/api-errors";

const page = (number: number) => ({ page: number, limit: MAX_PAGE_SIZE });

function defineCatalog<T, Id extends string | number>(
  name: string | string[],
  load: (page: number) => Promise<PageResult<T>>,
  idOf: (item: T) => Id,
  labelOf: (item: T) => string,
) {
  return (enabled: MaybeRefOrGetter<boolean> = true) => {
    const query = useQuery({
      key: [...(Array.isArray(name) ? name : [name]), "all"],
      staleTime: 300_000,
      enabled: () => toValue(enabled),
      query: () => fetchAll(load),
    });
    const items = computed<T[]>(() => query.data.value ?? []);
    const byId = computed(() => new Map(items.value.map((item) => [idOf(item), item])));
    const options = computed(() =>
      items.value.map((item) => ({ title: labelOf(item), value: idOf(item) })),
    );

    function label(id: Id | null | undefined): string {
      if (id === null || id === undefined) return "—";
      const item = byId.value.get(id);
      return item ? labelOf(item) : query.isLoading.value ? "…" : "—";
    }

    return { items, byId, options, label, isLoading: query.isLoading, error: query.error };
  };
}

export const useAcademicYears = defineCatalog<AcademicYear, string>(
  "academic-years",
  (n) => unwrap(api.GET("/academic-years", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => item.code,
);

export const useSemesters = defineCatalog<Semester, string>(
  "semesters",
  (n) => unwrap(api.GET("/semesters", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => item.name,
);

export const useCourses = defineCatalog<Course, string>(
  "courses",
  (n) => unwrap(api.GET("/courses", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => `${item.code} · ${item.name}`,
);

export const useCurriculums = defineCatalog<Curriculum, string>(
  "curriculums",
  (n) => unwrap(api.GET("/curriculums", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => `${item.code} · ${item.name}`,
);

export const useRooms = defineCatalog<Room, string>(
  "rooms",
  (n) => unwrap(api.GET("/rooms", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => (item.building ? `${item.code} · ${item.building}` : item.code),
);

export const useLessonPeriods = defineCatalog<LessonPeriod, number>(
  "lesson-periods",
  (n) => unwrap(api.GET("/lesson-periods", { params: { query: page(n) } })),
  (item) => item.period_no,
  (item) => `Tiết ${item.period_no} (${item.start_time.slice(0, 5)}–${item.end_time.slice(0, 5)})`,
);

export const useCourseClasses = defineCatalog<CourseClass, string>(
  "course-classes",
  (n) => unwrap(api.GET("/course-classes", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => item.class_code,
);

export const useRegistrationPeriods = defineCatalog<RegistrationPeriod, string>(
  "registration-periods",
  (n) => unwrap(api.GET("/registration-periods", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => item.name,
);

export const useLecturers = defineCatalog<LecturerProfile, string>(
  "lecturers",
  (n) => unwrap(api.GET("/lecturers", { params: { query: page(n) } })),
  (item) => item.user_id,
  lecturerLabel,
);

export const useStudents = defineCatalog<StudentProfile, string>(
  "students",
  (n) => unwrap(api.GET("/students", { params: { query: page(n) } })),
  (item) => item.user_id,
  (item) => item.student_code,
);

export const useUsers = defineCatalog<User, string>(
  ["admin", "users"],
  (n) => unwrap(api.GET("/auth/users", { params: { query: page(n) } })),
  (item) => item.id,
  (item) => `${item.full_name} · ${item.email}`,
);
