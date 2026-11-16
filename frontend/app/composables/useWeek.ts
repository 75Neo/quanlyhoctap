import { computed, ref } from "vue";

import { isoDate } from "@/utils/format";

function monday(date: Date): Date {
  const result = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  const day = result.getDay() || 7;
  result.setDate(result.getDate() - day + 1);
  return result;
}

export function useWeek() {
  const start = ref(monday(new Date()));
  const days = computed(() =>
    Array.from({ length: 7 }, (_, index) => {
      const day = new Date(start.value);
      day.setDate(day.getDate() + index);
      return day;
    }),
  );
  const from = computed(() => isoDate(days.value[0]!));
  const to = computed(() => isoDate(days.value[6]!));
  const isCurrent = computed(() => from.value === isoDate(monday(new Date())));

  function shift(weeks: number) {
    const next = new Date(start.value);
    next.setDate(next.getDate() + weeks * 7);
    start.value = next;
  }

  return {
    days,
    from,
    to,
    isCurrent,
    previous: () => shift(-1),
    next: () => shift(1),
    today: () => {
      start.value = monday(new Date());
    },
  };
}
