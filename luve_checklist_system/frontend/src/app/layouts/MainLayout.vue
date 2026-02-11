<script setup lang="ts">
import MainLayoutHeader from '@/app/layouts/MainLayoutHeader.vue'
import MainLayoutFooter from '@/app/layouts/MainLayoutFooter.vue'
import { useStartTransfer } from '@/features/checklist/composables/useStartTransfer'

const { startTransfer: executeTransfer } = useStartTransfer()

function startTransfer(): void {
  void executeTransfer()
}
</script>

<template>
  <div class="flex flex-col bg-gray-50 text-gray-900 min-h-screen">
    <MainLayoutHeader />
    <main class="flex-1 flex overflow-hidden main-container">
      <RouterView />
    </main>
    <MainLayoutFooter @start-transfer="startTransfer" />
  </div>
</template>
