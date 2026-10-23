<script setup lang="ts">
import { CircleHelp, GraduationCap } from "@lucide/vue";
import { useDisplay } from "vuetify";
import { computed } from "vue";
import { navigationFor } from "@/constants/navigation";
import { useSessionStore } from "@/stores/session";

const drawer = defineModel<boolean>({ required: true });

const { mdAndUp } = useDisplay();
const session = useSessionStore();

const groups = computed(() => (session.role ? navigationFor(session.role) : []));
</script>

<template>
  <v-navigation-drawer
    id="app-navigation"
    v-model="drawer"
    class="app-sidebar"
    :temporary="!mdAndUp"
    width="272"
  >
    <div class="flex h-full flex-col px-3 pb-5">
      <div class="mb-9 flex items-center gap-3 px-3 pt-7">
        <span class="grid size-11 place-items-center rounded-2xl bg-brand text-white shadow-sm">
          <GraduationCap :size="23" :stroke-width="1.7" />
        </span>
        <div>
          <p class="text-sm font-extrabold tracking-tight text-ink">
            Quản lý học tập<span class="text-brand">.</span>
          </p>
          <p class="mt-0.5 text-[10px] font-bold tracking-wide text-ink-soft">
            CỔNG QUẢN LÝ ĐÀO TẠO
          </p>
        </div>
      </div>
      <nav aria-label="Điều hướng chính" class="flex-1">
        <template v-for="(group, index) in groups" :key="group.title ?? index">
          <p class="sidebar-caption mb-3 px-4 pt-4">{{ group.title ?? "Không gian làm việc" }}</p>

          <v-list class="!bg-transparent" density="comfortable" nav>
            <v-list-item
              v-for="item in group.items"
              :key="item.to"
              :exact="true"
              :title="item.title"
              :to="item.to"
              rounded="xl"
            >
              <template #prepend>
                <component :is="item.icon" aria-hidden="true" :size="19" :stroke-width="1.8" />
              </template>
            </v-list-item>
          </v-list>
        </template>
      </nav>
      <div class="mx-1 mt-6 rounded-2xl border border-[#e4eae4] bg-white p-4">
        <div class="flex items-center gap-2 text-xs font-extrabold text-ink">
          <CircleHelp :size="16" class="text-brand" /> Cần hỗ trợ?
        </div>
        <p class="mt-2 text-[11px] leading-5 text-ink-soft">
          Liên hệ bộ phận quản trị đào tạo để được hướng dẫn.
        </p>
      </div>
      <div class="px-4 pt-5 text-[10px] font-medium text-[#98a59e]">Hệ thống quản lý học tập</div>
    </div>
  </v-navigation-drawer>
</template>
