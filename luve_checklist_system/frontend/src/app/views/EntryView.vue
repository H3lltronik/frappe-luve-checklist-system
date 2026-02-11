<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useToken } from '@/features/checklist/composables/useToken'

const router = useRouter()
const { isReady, ensureOnboardingData } = useToken()

onMounted(async () => {
  await ensureOnboardingData()
  if (isReady.value) {
    await router.replace({ name: 'start' })
  }
})
</script>

<template>
  <div
    class="min-h-screen flex items-center justify-center bg-white"
    data-testid="entry-view"
  >
    <p class="text-gray-500">Verificando acceso...</p>
  </div>
</template>
