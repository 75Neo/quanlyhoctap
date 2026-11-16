import { useAsyncState } from "@vueuse/core";
import { computed } from "vue";

import { describeFailure } from "@/utils/api-errors";

export function useAction<Args extends unknown[], Result>(
  action: (...args: Args) => Promise<Result>,
) {
  const { isLoading, error, execute } = useAsyncState<Result | undefined, Args>(action, undefined, {
    immediate: false,
  });
  const failure = computed(() => (error.value ? describeFailure(error.value) : null));

  function run(...args: Args) {
    return execute(0, ...args);
  }

  return { pending: isLoading, failure, error, run };
}
