import { ref, type Ref } from "vue";

import { useConfirm, type ConfirmOptions } from "@/composables/useConfirm";
import { useRefresh } from "@/composables/useRefresh";

export function useCrud<T>(...prefixes: string[][]) {
  const formOpen = ref(false);
  const editing = ref(null) as Ref<T | null>;
  const refresh = useRefresh(...prefixes);
  const confirm = useConfirm();

  function create() {
    editing.value = null;
    formOpen.value = true;
  }

  function edit(item: T) {
    editing.value = item;
    formOpen.value = true;
  }

  function remove(options: Omit<ConfirmOptions, "tone"> & { done: string }) {
    const { done, action, ...rest } = options;
    confirm.ask({
      confirmLabel: "Xoá",
      ...rest,
      tone: "danger",
      action: async () => {
        await action();
        refresh(done);
      },
    });
  }

  return { formOpen, editing, refresh, confirm, create, edit, remove };
}
