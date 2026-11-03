import { reactive, ref } from "vue";

export interface ConfirmOptions {
  title: string;
  message: string;
  confirmLabel?: string;
  tone?: "primary" | "danger";
  action: () => Promise<unknown>;
}

export function useConfirm() {
  const open = ref(false);
  const options = reactive<Required<ConfirmOptions>>({
    title: "",
    message: "",
    confirmLabel: "Xác nhận",
    tone: "primary",
    action: async () => {},
  });

  function ask(next: ConfirmOptions) {
    Object.assign(options, { confirmLabel: "Xác nhận", tone: "primary", ...next });
    open.value = true;
  }

  return { open, options, ask };
}
