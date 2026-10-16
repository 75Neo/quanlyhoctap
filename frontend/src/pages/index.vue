<script setup lang="ts">
// `definePage` is a compile-time macro: vue-router reads the literal argument at
// build time and strips the call. Importing it from `vue-router/auto` fails
// because that entry has no such runtime export. See SPEC-frontend-foundation.md.
definePage({
  redirect: "/login",
  meta: {
    requiresGuest: true,
  },
});
</script>

<template></template>
