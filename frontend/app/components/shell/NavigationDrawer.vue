<script setup lang="ts">
import { ChevronsLeft, ChevronsRight } from "@lucide/vue";
import { useLocalStorage } from "@vueuse/core";
import { computed } from "vue";
import { useRoute } from "vue-router";
import { useDisplay } from "vuetify";
import { VBtn } from "vuetify/components/VBtn";
import { VDivider } from "vuetify/components/VDivider";
import { VList, VListItem, VListSubheader } from "vuetify/components/VList";
import { VNavigationDrawer } from "vuetify/components/VNavigationDrawer";
import { VTooltip } from "vuetify/components/VTooltip";

import { HOME_ROUTE } from "#shared/types/role";
import AppLogo from "@/components/AppLogo.vue";
import { useSessionStore } from "@/stores/session";
import { matchNavigation, navigationFor } from "@/utils/navigation";

const drawer = defineModel<boolean>({ required: true });

const { mdAndUp } = useDisplay();
const session = useSessionStore();
const route = useRoute();

const collapsed = useLocalStorage("sidebar-collapsed", false);
const rail = computed(() => mdAndUp.value && collapsed.value);

const activeTo = computed(() =>
  session.role ? matchNavigation(session.role, session.isLocked, route.path)?.item.to : undefined,
);
const groups = computed(() => (session.role ? navigationFor(session.role, session.isLocked) : []));
</script>

<template>
  <VNavigationDrawer
    id="app-navigation"
    v-model="drawer"
    class="border-line border-r bg-[#f9fbf8] [&_.v-navigation-drawer\_\_content]:[scrollbar-width:thin] [&_.v-navigation-drawer\_\_content]:[scrollbar-color:rgba(var(--v-border-color),0.22)_transparent] [&_.v-navigation-drawer\_\_content]:[scrollbar-gutter:stable]"
    :rail="rail"
    rail-width="76"
    :temporary="!mdAndUp"
    width="272"
  >
    <template #prepend>
      <div
        class="border-line flex h-[72px] items-center border-b"
        :class="rail ? 'justify-center' : 'px-5'"
      >
        <RouterLink
          :to="HOME_ROUTE"
          class="focus-visible:outline-primary inline-flex rounded-xl no-underline focus-visible:outline-2 focus-visible:outline-offset-4"
        >
          <AppLogo :compact="rail" />
        </RouterLink>
      </div>
    </template>

    <nav aria-label="Điều hướng chính">
      <VList class="bg-transparent px-3 py-4" color="primary" density="compact" nav :slim="rail">
        <template v-for="(group, index) in groups" :key="group.title ?? index">
          <VDivider v-if="rail && index > 0" class="mx-2 my-3" />
          <VListSubheader
            v-else-if="!rail"
            class="text-ink-mute mt-2 min-h-8 px-3 text-[10px] font-extrabold tracking-[0.16em] uppercase opacity-100"
          >
            {{ group.title ?? "Không gian làm việc" }}
          </VListSubheader>
          <VTooltip
            v-for="item in group.items"
            :key="item.to"
            :disabled="!rail"
            location="end"
            :text="item.title"
          >
            <template #activator="{ props: tooltip }">
              <VListItem
                v-bind="tooltip"
                :active="activeTo === item.to"
                active-class="bg-brand-100 text-brand-800 [&_.v-list-item-title]:font-extrabold"
                :aria-label="rail ? item.title : undefined"
                class="text-ink-soft hover:text-ink mb-0.5 min-h-10 rounded-xl [&_.v-list-item-title]:text-[13px] [&_.v-list-item-title]:font-semibold"
                :class="rail ? 'flex! justify-center px-0 [&_.v-list-item\_\_content]:hidden' : ''"
                :title="rail ? undefined : item.title"
                :to="item.to"
              >
                <template #prepend>
                  <component
                    :is="item.icon"
                    aria-hidden="true"
                    :class="rail ? '' : 'mr-3'"
                    :size="19"
                    :stroke-width="1.8"
                  />
                </template>
              </VListItem>
            </template>
          </VTooltip>
        </template>
      </VList>
    </nav>

    <template #append>
      <div class="border-line flex justify-center border-t p-3">
        <VBtn
          v-if="mdAndUp"
          :aria-label="rail ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên'"
          :block="!rail"
          class="text-ink-mute text-[13px] font-semibold tracking-normal normal-case"
          :class="rail ? 'justify-center' : 'justify-start px-3'"
          :icon="rail"
          rounded="lg"
          variant="text"
          @click="collapsed = !collapsed"
        >
          <ChevronsRight v-if="rail" aria-hidden="true" :size="18" />
          <template v-else>
            <ChevronsLeft aria-hidden="true" class="mr-3" :size="18" /> Thu gọn
          </template>
        </VBtn>
      </div>
    </template>
  </VNavigationDrawer>
</template>
