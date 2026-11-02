<script setup lang="ts">
import { VList, VListItem } from "vuetify/components/VList";
import { VNavigationDrawer } from "vuetify/components/VNavigationDrawer";
import { LifeBuoy } from "@lucide/vue";
import { computed } from "vue";
import { useDisplay } from "vuetify";
import AppLogo from "@/components/AppLogo.vue";
import { useSessionStore } from "@/stores/session";
import { navigationFor } from "@/utils/navigation";

const drawer = defineModel<boolean>({ required: true });

const { mdAndUp } = useDisplay();
const session = useSessionStore();

const groups = computed(() => (session.role ? navigationFor(session.role, session.isLocked) : []));
</script>

<template>
  <VNavigationDrawer
    id="app-navigation"
    v-model="drawer"
    class="border-r border-line bg-[#f9fbf8]"
    :temporary="!mdAndUp"
    width="276"
  >
    <div class="flex h-full flex-col px-4 pb-5">
      <div class="flex h-[72px] items-center px-2">
        <AppLogo />
      </div>

      <nav aria-label="Điều hướng chính" class="mt-4 flex-1">
        <template v-for="(group, index) in groups" :key="group.title ?? index">
          <p
            class="mt-4 mb-2 px-3 text-[10px] font-extrabold tracking-[0.17em] text-ink-mute uppercase"
          >
            {{ group.title ?? "Không gian làm việc" }}
          </p>
          <VList class="bg-transparent p-0" density="comfortable" nav>
            <VListItem
              v-for="item in group.items"
              :key="item.to"
              active-class="bg-brand-100 font-extrabold text-brand-800"
              class="mb-1 min-h-11 rounded-xl text-[13px] font-semibold text-ink-soft hover:text-ink"
              exact
              :title="item.title"
              :to="item.to"
            >
              <template #prepend>
                <component
                  :is="item.icon"
                  aria-hidden="true"
                  class="mr-3"
                  :size="19"
                  :stroke-width="1.8"
                />
              </template>
            </VListItem>
          </VList>
        </template>
      </nav>

      <div class="rounded-2xl border border-line bg-card p-4">
        <p class="flex items-center gap-2 text-xs font-extrabold text-ink">
          <LifeBuoy :size="16" class="text-brand" /> Cần hỗ trợ?
        </p>
        <p class="mt-2 text-[11px] leading-5 text-ink-soft">
          Liên hệ bộ phận quản trị đào tạo để được hướng dẫn.
        </p>
      </div>
    </div>
  </VNavigationDrawer>
</template>
