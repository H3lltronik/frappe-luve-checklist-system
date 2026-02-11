<script setup lang="ts">
defineProps<{
  progress: number
}>()
</script>

<template>
  <div class="w-full max-w-md flex flex-col gap-1.5">
    <div class="flex justify-between items-center">
      <span class="text-[10px] font-bold text-gray-500 uppercase tracking-wider">
        Subiendo archivos
      </span>
      <span class="text-xs font-mono font-bold text-gray-900">{{ Math.round(progress) }}%</span>
    </div>
    <div class="h-2 w-full bg-gray-200 rounded-full overflow-hidden">
      <div
        class="h-full bg-primary rounded-full transition-all duration-300 ease-out"
        :style="{ width: `${Math.min(100, Math.max(0, progress))}%` }"
      />
    </div>
  </div>
</template>
