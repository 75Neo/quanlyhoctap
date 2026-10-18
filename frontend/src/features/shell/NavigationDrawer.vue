<script setup lang="ts">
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
    :temporary="!mdAndUp"
    width="288"
  >
    <nav aria-label="Điều hướng chính">
      <template v-for="(group, index) in groups" :key="group.title ?? index">
        <v-list-subheader v-if="group.title" class="font-semibold text-ink-soft">
          {{ group.title }}
        </v-list-subheader>

        <v-list density="comfortable" nav>
          <v-list-item
            v-for="item in group.items"
            :key="item.to"
            :exact="true"
            :title="item.title"
            :to="item.to"
            rounded="lg"
          >
            <template #prepend>
              <component :is="item.icon" aria-hidden="true" class="size-5" />
            </template>
          </v-list-item>
        </v-list>
      </template>
    </nav>
  </v-navigation-drawer>
</template>
