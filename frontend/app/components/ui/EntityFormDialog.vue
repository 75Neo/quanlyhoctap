<script setup lang="ts">
import { computed, reactive, watch } from "vue";
import { VSwitch } from "vuetify/components/VSwitch";
import { VTextarea } from "vuetify/components/VTextarea";

import MarkdownEditor from "@/components/markdown/MarkdownEditor.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import FormDialog from "@/components/ui/FormDialog.vue";
import { useAction } from "@/composables/useAction";
import {
  fromInput,
  rulesFor,
  sameValue,
  toInput,
  type FormField,
  type FormValues,
} from "@/utils/form";

const open = defineModel<boolean>({ required: true });
const props = withDefaults(
  defineProps<{
    title: string;
    editTitle?: string;
    description?: string;
    fields: FormField[];
    item?: object | null;
    initial?: FormValues;
    width?: number;
    save: (values: FormValues, changes: FormValues) => Promise<string | undefined | void>;
  }>(),
  { item: null, initial: () => ({}), width: 600 },
);
const emit = defineEmits<{ saved: [message: string] }>();

const values = reactive<FormValues>({});
const isEdit = computed(() => props.item !== null);
const original = computed(() => (props.item ?? {}) as FormValues);
const visible = computed(() =>
  props.fields.filter((field) =>
    isEdit.value ? field.onEdit !== false : field.onCreate !== false,
  ),
);

const INPUT_TYPES: Record<string, string> = {
  number: "number",
  date: "date",
  datetime: "datetime-local",
  time: "time",
};

const submit = useAction(async () => {
  const converted: FormValues = {};
  for (const field of visible.value) {
    const value = fromInput(field, values[field.key]);
    if (value === null && field.optional && !isEdit.value) continue;
    converted[field.key] = value;
  }
  const changes: FormValues = {};
  if (isEdit.value) {
    for (const field of visible.value) {
      if (!sameValue(field, original.value[field.key], converted[field.key])) {
        changes[field.key] = converted[field.key];
      }
    }
    if (Object.keys(changes).length === 0) {
      open.value = false;
      return;
    }
  }
  const message = await props.save(converted, changes);
  emit("saved", message || (isEdit.value ? "Đã lưu thay đổi." : "Đã tạo mới."));
  open.value = false;
});

watch(open, (value) => {
  if (!value) return;
  submit.error.value = undefined;
  for (const key of Object.keys(values)) delete values[key];
  for (const field of props.fields) {
    const source = isEdit.value ? original.value[field.key] : props.initial[field.key];
    values[field.key] = toInput(field, source);
  }
});
</script>

<template>
  <FormDialog
    v-model="open"
    :description="description"
    :failure="submit.failure.value"
    :pending="submit.pending.value"
    :submit-label="isEdit ? 'Lưu thay đổi' : 'Tạo mới'"
    :title="isEdit ? (editTitle ?? title) : title"
    :width="width"
    @submit="submit.run()"
  >
    <div class="grid gap-x-4 sm:grid-cols-2">
      <template v-for="field in visible" :key="field.key">
        <div
          :class="[
            field.wide || field.type === 'textarea' || field.type === 'markdown'
              ? 'sm:col-span-2'
              : '',
            field.hint ? 'mb-3' : '',
          ]"
        >
          <AppSelect
            v-if="field.type === 'select'"
            v-model="values[field.key]"
            :clearable="field.optional"
            :hint="field.hint"
            :items="field.items ?? []"
            :label="field.label"
            :persistent-hint="Boolean(field.hint)"
            :rules="rulesFor(field)"
            :searchable="field.searchable"
          />
          <VSwitch
            v-else-if="field.type === 'switch'"
            v-model="values[field.key]"
            class="mb-2"
            color="primary"
            density="comfortable"
            hide-details
            inset
            :label="field.label"
          />
          <MarkdownEditor
            v-else-if="field.type === 'markdown'"
            v-model="values[field.key] as string"
            :hint="field.hint"
            :label="field.label"
            :max-length="field.maxLength"
            :rules="rulesFor(field)"
          />
          <VTextarea
            v-else-if="field.type === 'textarea'"
            v-model="values[field.key] as string"
            auto-grow
            color="primary"
            :counter="field.maxLength"
            density="comfortable"
            :hint="field.hint"
            :label="field.label"
            rounded="lg"
            rows="3"
            :rules="rulesFor(field)"
            variant="outlined"
          />
          <AppTextField
            v-else
            v-model="values[field.key]"
            :hint="field.hint"
            :label="field.label"
            :max="field.max"
            :min="field.min"
            :persistent-hint="Boolean(field.hint)"
            :rules="rulesFor(field)"
            :step="field.step"
            :type="INPUT_TYPES[field.type ?? 'text'] ?? 'text'"
          />
        </div>
      </template>
    </div>
    <slot />
  </FormDialog>
</template>
