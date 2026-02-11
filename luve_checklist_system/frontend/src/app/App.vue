<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <div class="h-full min-h-screen w-full">
    <RouterView v-slot="{ Component, route }">
      <Transition name="fade" mode="out-in">
        <component :is="Component" :key="route.path" class="h-full min-h-screen" />
      </Transition>
    </RouterView>
  </div>
</template>
