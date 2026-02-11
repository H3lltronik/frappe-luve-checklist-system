<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { storeToRefs } from 'pinia'
import HelloWorld from '@/components/HelloWorld.vue'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'

const { totalCount } = storeToRefs(useChecklistStore())
</script>

<template>
  <div class="p-4">
    <nav class="flex gap-3 flex-wrap mb-4 items-center">
      <span class="text-gray-500 text-sm mr-2">{{ totalCount }} requisitos en checklist</span>
      <RouterLink to="/start" class="text-blue-600 hover:underline">Start</RouterLink>
      <RouterLink to="/upload_zone" class="text-blue-600 hover:underline">Upload zone</RouterLink>
      <RouterLink to="/complete" class="text-blue-600 hover:underline">Complete</RouterLink>
      <RouterLink to="/partially_finished" class="text-blue-600 hover:underline">Partially finished</RouterLink>
    </nav>
    <a href="https://vite.dev" target="_blank" class="inline-block bg-red-500 p-4 rounded">
      <img src="/vite.svg" class="logo" alt="Vite logo" />
    </a>
    <a href="https://vuejs.org/" target="_blank">
      <img src="@/assets/vue.svg" class="logo vue" alt="Vue logo" />
    </a>
  </div>
  <HelloWorld msg="Vite + Vue" />
</template>
