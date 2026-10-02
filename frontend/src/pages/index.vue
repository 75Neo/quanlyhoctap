<script setup lang="ts">
import { definePage } from 'vue-router/auto'

definePage({
  redirect: '/login',
  meta: {
    requiresGuest: true
  }
})
</script>

<template>

</template>