import { onBeforeUnmount, ref, watch, type Ref } from "vue";

/**
 * Returns focus to the element that opened a dialog once it closes. Vuetify
 * only restores focus for overlays that own an activator, which a dialog driven
 * by `v-model` does not, so keyboard users would be dropped at the top of the
 * page after every dialog.
 */
export function useReturnFocus(isOpen: Ref<boolean>) {
  const trigger = ref<HTMLElement | null>(null);

  watch(isOpen, (open) => {
    if (open) {
      const active = document.activeElement;
      trigger.value = active instanceof HTMLElement && active !== document.body ? active : null;
      return;
    }

    trigger.value?.focus({ preventScroll: true });
    trigger.value = null;
  });

  onBeforeUnmount(() => {
    trigger.value = null;
  });
}
