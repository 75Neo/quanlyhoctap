import { defineStore } from "pinia";
import { ref } from "vue";

export const useNoticeStore = defineStore("notice", () => {
  const message = ref("");

  function show(text: string) {
    message.value = text;
  }

  function dismiss() {
    message.value = "";
  }

  return { message, show, dismiss };
});
