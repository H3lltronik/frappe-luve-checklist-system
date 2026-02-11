<script setup lang="ts">
import MainLayoutHeader from '@/app/layouts/MainLayoutHeader.vue'
</script>

<template>
  <div class="flex flex-col bg-gray-50 text-gray-900 min-h-screen">
    <MainLayoutHeader />
    <main class="flex-1 flex overflow-hidden main-container">
      <RouterView />
    </main>
  </div>
</template>
