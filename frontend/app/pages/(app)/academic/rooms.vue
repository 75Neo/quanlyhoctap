<script setup lang="ts">
import { DoorOpen, Plus, RefreshCw, Search } from "@lucide/vue";
import { refDebounced } from "@vueuse/core";
import { computed, ref } from "vue";

import type { components } from "#shared/types/api";
import { ROOM_STATUS, type Room, type RoomStatus } from "#shared/types/scheduling";
import DataPanel from "@/components/DataPanel.vue";
import PageHeader from "@/components/PageHeader.vue";
import AppButton from "@/components/ui/AppButton.vue";
import AppDataTable from "@/components/ui/AppDataTable.vue";
import AppSelect from "@/components/ui/AppSelect.vue";
import AppTextField from "@/components/ui/AppTextField.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import EntityFormDialog from "@/components/ui/EntityFormDialog.vue";
import RowActions from "@/components/ui/RowActions.vue";
import StatusChip from "@/components/ui/StatusChip.vue";
import { useCrud } from "@/composables/useCrud";
import { usePagedList } from "@/composables/usePagedList";
import { useRole } from "@/composables/useRole";
import { api } from "@/utils/api";
import { ensure, unwrap } from "@/utils/api-errors";
import { choices, type FormField, type FormValues } from "@/utils/form";

definePage({ meta: { roles: ["ACADEMIC_AFFAIRS", "ADMIN"], title: "Phòng học" } });

type Schemas = components["schemas"];

const MESSAGES = {
  404: "Không tìm thấy phòng học.",
  409: "Mã phòng đã tồn tại hoặc phòng đang được xếp lịch.",
};

const { isAffairs } = useRole();
const search = ref<string | null>("");
const term = refDebounced(search, 350);
const keyword = computed(() => term.value?.trim() || undefined);
const status = ref<RoomStatus | null>(null);
const list = usePagedList({
  key: ["rooms"],
  filters: () => ({
    search: keyword.value,
    status: status.value ?? undefined,
  }),
  load: (query) => unwrap(api.GET("/rooms", { params: { query } })),
});

const headers = [
  { title: "Phòng", key: "code" },
  { title: "Toà nhà", key: "building" },
  { title: "Sức chứa", key: "capacity", align: "end" as const },
  { title: "Trạng thái", key: "status" },
  { title: "", key: "actions", sortable: false, align: "end" as const },
];

const fields: FormField[] = [
  { key: "code", label: "Mã phòng", maxLength: 20 },
  { key: "building", label: "Toà nhà", maxLength: 100 },
  { key: "capacity", label: "Sức chứa", type: "number", min: 1, max: 1000 },
  {
    key: "status",
    label: "Trạng thái",
    type: "select",
    items: choices(ROOM_STATUS),
    default: "AVAILABLE",
  },
];

const crud = useCrud<Room>(["rooms"]);

async function save(values: FormValues, changes: FormValues) {
  if (crud.editing.value) {
    await ensure(
      api.PATCH("/rooms/{id}", {
        params: { path: { id: crud.editing.value.id } },
        body: changes as Schemas["UpdateRoomBody"],
      }),
      MESSAGES,
    );
    return "Đã cập nhật phòng học.";
  }
  await ensure(api.POST("/rooms", { body: values as Schemas["CreateRoomBody"] }), MESSAGES);
  return "Đã thêm phòng học.";
}

function remove(item: Room) {
  crud.remove({
    title: "Xoá phòng học",
    message: `Xoá phòng ${item.code}? Phòng đang được xếp lịch học hoặc lịch thi sẽ không xoá được.`,
    done: "Đã xoá phòng học.",
    action: () =>
      ensure(api.DELETE("/rooms/{id}", { params: { path: { id: item.id } } }), MESSAGES),
  });
}
</script>

<template>
  <div>
    <PageHeader
      description="Phòng dùng để xếp lịch học và lịch thi."
      eyebrow="Tổ chức giảng dạy"
      title="Phòng học"
    >
      <template v-if="isAffairs" #actions>
        <AppButton :prepend-icon="Plus" size="large" @click="crud.create()" tone="primary">
          Thêm phòng học
        </AppButton>
      </template>
    </PageHeader>

    <DataPanel
      :icon="DoorOpen"
      :subtitle="`${list.total.value} phòng học`"
      title="Danh sách phòng học"
    >
      <template #actions>
        <AppButton
          :loading="list.isLoading.value"
          :prepend-icon="RefreshCw"
          size="small"
          @click="list.refetch()"
          tone="text"
        >
          Làm mới
        </AppButton>
      </template>
      <div class="border-line grid gap-3 border-b px-5 py-4 sm:grid-cols-2 sm:px-7">
        <AppTextField
          v-model="search"
          clearable
          hide-details
          label="Tìm mã phòng hoặc toà nhà"
          :maxlength="100"
          :prepend-inner-icon="Search"
        />
        <AppSelect
          v-model="status"
          clearable
          hide-details
          :items="choices(ROOM_STATUS)"
          label="Trạng thái"
        />
      </div>
      <AppDataTable
        v-model:limit="list.limit.value"
        v-model:page="list.page.value"
        :empty-icon="DoorOpen"
        :empty-title="keyword || status ? 'Không có phòng học phù hợp' : 'Chưa có phòng học nào'"
        :failure="list.failure.value"
        :headers="headers"
        :items="list.items.value"
        :loading="list.isLoading.value"
        :total="list.total.value"
        @retry="list.refetch()"
      >
        <template #item.code="{ item }"
          ><span class="text-ink font-bold">{{ item.code }}</span></template
        >
        <template #item.building="{ item }">{{ item.building || "—" }}</template>
        <template #item.status="{ item }"
          ><StatusChip :status="ROOM_STATUS[item.status]"
        /></template>
        <template #item.actions="{ item }">
          <RowActions
            v-if="isAffairs"
            :name="`phòng ${item.code}`"
            @edit="crud.edit(item)"
            @remove="remove(item)"
          />
        </template>
      </AppDataTable>
    </DataPanel>

    <EntityFormDialog
      v-model="crud.formOpen.value"
      edit-title="Sửa phòng học"
      :fields="fields"
      :item="crud.editing.value"
      :save="save"
      title="Thêm phòng học"
      @saved="crud.refresh"
    />
    <ConfirmDialog v-model="crud.confirm.open.value" v-bind="crud.confirm.options" />
  </div>
</template>
