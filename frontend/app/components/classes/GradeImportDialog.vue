<script setup lang="ts">
import { Download, FileSpreadsheet, Upload, X } from "@lucide/vue";
import { computed, ref, useId, watch } from "vue";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VFileInput } from "vuetify/components/VFileInput";
import { VSpacer } from "vuetify/components/VGrid";

import type { GradeImportIssue, GradeImportPreview } from "#shared/types/grading";
import AppAlert from "@/components/ui/AppAlert.vue";
import AppButton from "@/components/ui/AppButton.vue";
import { useAction } from "@/composables/useAction";
import { useReturnFocus } from "@/composables/useReturnFocus";
import { api } from "@/utils/api";
import { ApiError, assertOk, failureMessage, unwrap } from "@/utils/api-errors";
import { downloadBlob } from "@/utils/download";

const MESSAGES = {
  403: "Bạn không phụ trách lớp này.",
  404: "Không tìm thấy lớp học phần.",
  409: "Lớp đã chốt điểm hoặc đã bị huỷ.",
  413: "Tệp vượt quá 5 MB.",
  503: "Không lưu được phiên nhập điểm. Vui lòng thử lại.",
};

const open = defineModel<boolean>({ required: true });
const props = defineProps<{ classId: string; classCode: string }>();
const emit = defineEmits<{ imported: [message: string] }>();

const titleId = useId();
useReturnFocus(open);

const file = ref<File | null>(null);
const preview = ref<GradeImportPreview | null>(null);
const issues = ref<GradeImportIssue[]>([]);

const template = useAction(() =>
  downloadBlob(
    api.GET("/grades/classes/{course_class_id}/import-template", {
      params: { path: { course_class_id: props.classId } },
      parseAs: "blob",
    }),
    `mau-nhap-diem-${props.classCode}.csv`,
    MESSAGES,
  ),
);

const check = useAction(async () => {
  preview.value = null;
  issues.value = [];
  const upload = file.value;
  if (!upload) return;
  const { data, error, response } = await api.POST(
    "/grades/classes/{course_class_id}/import/preview",
    {
      params: { path: { course_class_id: props.classId } },
      body: { file: upload as unknown as string },
      bodySerializer: () => {
        const form = new FormData();
        form.append("file", upload);
        return form;
      },
    },
  );
  const detail = (error as { detail?: unknown } | undefined)?.detail;
  if (response.status === 422 && Array.isArray(detail)) {
    issues.value = detail.filter(
      (item): item is GradeImportIssue =>
        typeof item === "object" && item !== null && "row" in item,
    );
    if (issues.value.length) return;
    throw new ApiError(
      typeof detail === "string"
        ? detail
        : failureMessage(422, { 422: "Chỉ hỗ trợ tệp .xlsx đúng mẫu." }),
      422,
    );
  }
  assertOk(response, { ...MESSAGES, 422: "Chỉ hỗ trợ tệp .xlsx đúng mẫu." });
  preview.value = data as unknown as GradeImportPreview;
});

const confirm = useAction(async () => {
  const token = preview.value?.confirm_token;
  if (!token) return;
  const result = (await unwrap(
    api.POST("/grades/classes/{course_class_id}/import/confirm", {
      params: { path: { course_class_id: props.classId } },
      body: { confirm_token: token },
    }),
    { ...MESSAGES, 422: "Phiên xác nhận đã hết hạn. Vui lòng kiểm tra lại tệp." },
  )) as { imported_rows?: number };
  emit("imported", `Đã nhập ${result.imported_rows ?? 0} điểm từ tệp.`);
  open.value = false;
});

const failure = computed(
  () => template.failure.value ?? check.failure.value ?? confirm.failure.value,
);

watch(open, (value) => {
  if (!value) return;
  file.value = null;
  preview.value = null;
  issues.value = [];
  for (const action of [template, check, confirm]) action.error.value = undefined;
});
watch(file, () => {
  preview.value = null;
  issues.value = [];
});
</script>

<template>
  <VDialog
    v-model="open"
    :aria-labelledby="titleId"
    max-width="620"
    :persistent="confirm.pending.value"
    scrollable
  >
    <VCard class="bg-card rounded-3xl p-2 sm:p-3" variant="flat">
      <VCardTitle :id="titleId" class="text-ink pt-5 text-xl font-extrabold tracking-[-0.03em]">
        Nhập điểm từ tệp
      </VCardTitle>
      <VCardText class="text-ink-soft flex flex-col gap-4 pt-4 text-sm leading-6">
        <ol class="list-decimal space-y-1 pl-5">
          <li>
            Tải tệp mẫu của lớp {{ classCode }} (mỗi dòng là một sinh viên và một thành phần điểm).
          </li>
          <li>
            Điền cột <code>score</code> (0–10), giữ nguyên hai cột còn lại, rồi lưu dưới dạng
            <strong>.xlsx</strong>.
          </li>
          <li>Tải tệp lên để kiểm tra, sau đó xác nhận để ghi điểm.</li>
        </ol>
        <AppButton
          class="self-start"
          :loading="template.pending.value"
          :prepend-icon="Download"
          @click="template.run()"
          tone="tonal"
        >
          Tải tệp mẫu
        </AppButton>

        <AppAlert v-if="failure" density="comfortable" type="error">{{ failure }}</AppAlert>

        <VFileInput
          v-model="file"
          accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
          color="primary"
          density="comfortable"
          hide-details
          label="Tệp điểm (.xlsx, tối đa 5 MB)"
          prepend-icon=""
          :clear-icon="X"
          :prepend-inner-icon="FileSpreadsheet"
          rounded="lg"
          show-size
          variant="outlined"
        />

        <AppAlert v-if="issues.length" density="comfortable" type="warning">
          <p class="font-bold">Tệp có {{ issues.length }} lỗi, chưa có điểm nào được ghi:</p>
          <ul class="mt-1 max-h-48 list-disc overflow-auto pl-5">
            <li v-for="issue in issues" :key="`${issue.row}-${issue.detail}`">
              {{ issue.row ? `Dòng ${issue.row}: ` : "" }}{{ issue.detail }}
            </li>
          </ul>
        </AppAlert>
        <AppAlert v-if="preview" density="comfortable" type="success">
          Tệp hợp lệ: {{ preview.valid_rows }} điểm sẵn sàng ghi. Phiên xác nhận hết hạn sau
          {{ Math.round(preview.expires_in_seconds / 60) }} phút.
        </AppAlert>
      </VCardText>
      <VCardActions class="gap-2 px-6 pb-5">
        <VSpacer />
        <AppButton :disabled="confirm.pending.value" @click="open = false" tone="text"
          >Huỷ</AppButton
        >
        <AppButton
          v-if="!preview"
          :disabled="!file"
          :loading="check.pending.value"
          :prepend-icon="Upload"
          @click="check.run()"
          tone="primary"
        >
          Kiểm tra tệp
        </AppButton>
        <AppButton v-else :loading="confirm.pending.value" @click="confirm.run()" tone="primary">
          Ghi {{ preview.valid_rows }} điểm
        </AppButton>
      </VCardActions>
    </VCard>
  </VDialog>
</template>
