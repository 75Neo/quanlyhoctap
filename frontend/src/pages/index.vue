<script setup lang="ts">
// `vue-router/auto` no longer re-exports `definePage` at runtime in vue-router 5;
// the macro lives in `vue-router/experimental`. See SPEC-frontend-foundation.md.
import { definePage } from "vue-router/experimental";

definePage({
  redirect: "/login",
  meta: {
    requiresGuest: true,
  },
});
</script>

<template></template>
