<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'
import UploadProgressBar from '@/app/components/UploadProgressBar.vue'

const emit = defineEmits<{
  startTransfer: []
}>()

const { completedCount, totalCount, sendingFiles, uploadProgress } = storeToRefs(
  useChecklistStore()
)

function onStartTransfer(): void {
  emit('startTransfer')
}
</script>

<template>
  <footer class="h-16 sm:h-20 border-t border-gray-200 bg-white shrink-0">
    <div class="main-container h-full px-4 sm:px-6 flex justify-between items-center">
      <div class="hidden lg:flex lg:items-center lg:gap-10 lg:flex-1 lg:min-w-0">
        <div class="flex flex-col shrink-0">
          <span class="text-[9px] font-bold text-gray-500 uppercase tracking-widest mb-1">
            Workflow Status
          </span>
          <div class="flex items-center gap-2">
            <div class="w-2 h-2 rounded-full bg-primary shadow-sm animate-pulse" />
            <span class="text-sm font-bold text-gray-900">EN DOCUMENTACIÓN</span>
          </div>
        </div>
        <div class="h-8 w-px bg-gray-200 shrink-0" />

        <Transition
          mode="out-in"
          enter-active-class="transition duration-300 ease-out"
          enter-from-class="translate-y-4 opacity-0"
          enter-to-class="translate-y-0 opacity-100"
          leave-active-class="transition duration-300 ease-in"
          leave-from-class="translate-y-0 opacity-100"
          leave-to-class="-translate-y-4 opacity-0"
        >
          <div
            v-if="!sendingFiles"
            key="stats"
            class="flex items-center gap-10 flex-1 min-w-0"
          >
            <div class="flex flex-col shrink-0">
              <span class="text-[9px] font-bold text-gray-500 uppercase tracking-widest mb-1">
                Completion
              </span>
              <span class="text-sm font-mono font-bold text-gray-900">
                {{ completedCount }} <span class="text-gray-500">/ {{ totalCount }}</span>
              </span>
            </div>
            <div class="h-8 w-px bg-gray-200 shrink-0" />
            <div class="flex items-center gap-2 text-gray-500 shrink-0">
              <span class="material-symbols-outlined text-sm text-primary">verified_user</span>
              <span class="text-[10px] font-bold uppercase tracking-tight">
                Conexión segura con cifrado SSL de 256 bits
              </span>
            </div>
          </div>
          <div v-else key="progress" class="flex-1 min-w-0 flex items-center pl-2">
            <UploadProgressBar :progress="uploadProgress" />
          </div>
        </Transition>
      </div>
      <button
        type="button"
        class="btn-gradient text-white font-bold px-6 sm:px-8 h-10 rounded flex items-center gap-2 transition-all shadow-md w-full sm:w-auto justify-center shrink-0"
        :disabled="sendingFiles"
        @click="onStartTransfer"
      >
        <span class="text-xs uppercase tracking-widest">INICIAR TRANSFERENCIA</span>
        <span class="material-symbols-outlined text-sm">rocket_launch</span>
      </button>
    </div>
  </footer>
</template>
