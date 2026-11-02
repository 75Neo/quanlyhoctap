import { useActiveElement } from "@vueuse/core";
import { watch, type Ref } from "vue";

export function useReturnFocus(isOpen: Ref<boolean>) {
  const active = useActiveElement();
  let trigger: HTMLElement | null = null;

  watch(isOpen, (open) => {
    if (open) {
      trigger = active.value && active.value !== document.body ? active.value : null;
      return;
    }
    trigger?.focus({ preventScroll: true });
    trigger = null;
  });
}
