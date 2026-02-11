<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { ChecklistRequirement, RequirementDetailPayload, AllowedFormat } from '../types'
import { RequirementStatus } from '../types'
import { formatFileSize } from '@/utils/file-size'
import { useChecklistStore } from '../stores/checklist.store'
import { validateFiles, buildAcceptAttribute } from '../utils/file-validation'
import { toast } from 'vue-sonner'

const props = defineProps<{
  selectedRequirement: ChecklistRequirement | null
  selectedDetail: RequirementDetailPayload | null
}>()

const store = useChecklistStore()
const fileInputRef = ref<HTMLInputElement | null>(null)

const requirementId = computed(() => props.selectedRequirement?.id ?? '')

const pendingFiles = computed(() =>
  requirementId.value ? store.getPendingFiles(requirementId.value) : []
)

const acceptAttribute = computed(() => {
  if (!props.selectedDetail) return ''
  return buildAcceptAttribute(props.selectedDetail.allowedFormats.map((f) => f.mime))
})

const canAddMore = computed(() => {
  if (!props.selectedDetail || !requirementId.value) return false
  return pendingFiles.value.length < props.selectedDetail.maxFiles
})

const isUploadButtonDisabled = computed(() => !canAddMore.value)

function openFilePicker(): void {
  if (isUploadButtonDisabled.value) return
  fileInputRef.value?.click()
}

function onFileChange(event: Event): void {
  const input = event.target as HTMLInputElement
  const files = input.files
  if (!files?.length || !props.selectedDetail || !requirementId.value) {
    input.value = ''
    return
  }

  const allowedMimes = props.selectedDetail.allowedFormats.map((f) => f.mime)
  const currentCount = pendingFiles.value.length
  const slotLeft = props.selectedDetail.maxFiles - currentCount
  const newFiles = Array.from(files).slice(0, slotLeft)

  const result = validateFiles(newFiles, {
    allowedMimeTypes: allowedMimes,
    maxFiles: slotLeft,
    maxSizePerFile: props.selectedDetail.maxSize,
  })

  if (!result.valid) {
    result.errors.forEach((msg) => toast.error(msg))
    input.value = ''
    return
  }

  store.addFilesToRequirement(requirementId.value, newFiles)
  input.value = ''
}

function removeFile(index: number): void {
  if (!requirementId.value) return
  store.removeFileFromRequirement(requirementId.value, index)
}

function formatForFile(file: File): AllowedFormat | undefined {
  return props.selectedDetail?.allowedFormats.find((f) => f.mime === file.type)
}

// Con al menos 1 archivo elegido el requerimiento se marca READY; con 0 vuelve a PENDING.
watch(
  [pendingFiles, () => props.selectedDetail],
  () => {
    if (!requirementId.value || !props.selectedDetail) return
    const count = pendingFiles.value.length
    const newStatus = count >= 1 ? RequirementStatus.READY : RequirementStatus.PENDING
    store.setRequirementStatus(requirementId.value, newStatus)
  },
  { immediate: true }
)
</script>

<template>
  <div class="p-6">
    <div
      class="aspect-video w-full bg-gray-100 rounded-lg overflow-hidden mb-6 border border-gray-200 flex items-center justify-center relative group"
    >
      <img
        v-if="selectedRequirement?.descriptionImage"
        alt="Document Preview"
        class="w-full h-full object-cover opacity-90 transition-all"
        :src="selectedRequirement.descriptionImage"
      />
      <span v-else class="material-symbols-outlined text-6xl text-gray-300">image</span>
    </div>

    <div v-if="selectedDetail" class="mb-8">
      <h3 class="text-xs font-bold text-primary tracking-widest uppercase mb-2">
        Especificación del Requisito
      </h3>
      <h2 class="text-xl font-bold mb-3 text-gray-900">{{ selectedDetail.title }}</h2>
      <p class="text-sm text-gray-500 leading-relaxed">{{ selectedDetail.specification }}</p>
    </div>

    <div v-if="selectedDetail" class="space-y-6">
      <div>
        <h4 class="text-[10px] font-bold text-gray-500 uppercase mb-3 tracking-wider">
          Reglas Técnicas de Validación
        </h4>
        <div class="space-y-2">
          <div class="flex justify-between items-center py-2 border-b border-gray-200/50">
            <span class="text-xs text-gray-700/70">Cantidad máxima</span>
            <span class="text-xs font-mono font-bold text-gray-900">
              {{ selectedDetail.maxFiles }} archivo(s)
            </span>
          </div>
          <div class="flex justify-between items-center py-2 border-b border-gray-200/50">
            <span class="text-xs text-gray-700/70">Tamaño máximo</span>
            <span class="text-xs font-mono font-bold text-gray-900">
              {{ formatFileSize(selectedDetail.maxSize) }}
            </span>
          </div>
          <div class="py-2 border-b border-gray-200/50">
            <div class="flex justify-between items-center mb-3">
              <span class="text-xs text-gray-700/70">Formatos permitidos</span>
              <span class="text-xs font-mono font-bold text-primary">
                {{ selectedDetail.allowedFormats.length }} tipos
              </span>
            </div>
            <div class="grid grid-cols-4 gap-2">
              <div
                v-for="fmt in selectedDetail.allowedFormats"
                :key="fmt.mime"
                class="flex items-center justify-center p-2 bg-gray-50/50 rounded-md border border-gray-200/50 hover:bg-gray-100/50 transition-colors cursor-help"
                :title="fmt.mime"
              >
                <div
                  class="w-8 h-8 rounded border flex items-center justify-center shrink-0"
                  :class="fmt.badgeClass"
                >
                  <span class="text-[10px] font-bold">{{ fmt.label }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Lista de archivos elegidos -->
      <div v-if="pendingFiles.length > 0" class="space-y-2">
        <h4 class="text-[10px] font-bold text-gray-500 uppercase mb-2 tracking-wider">
          Archivos elegidos
        </h4>
        <ul class="space-y-1.5">
          <li
            v-for="(file, index) in pendingFiles"
            :key="`${file.name}-${index}`"
            class="flex items-center gap-2 py-2 px-3 rounded-md bg-gray-50/80 border border-gray-200/50"
          >
            <div
              class="w-8 h-8 rounded border flex items-center justify-center shrink-0 text-[10px] font-bold"
              :class="formatForFile(file)?.badgeClass ?? 'bg-gray-100 border-gray-200 text-gray-600'"
            >
              {{ formatForFile(file)?.label ?? '?' }}
            </div>
            <span class="text-xs text-gray-800 truncate flex-1 min-w-0" :title="file.name">
              {{ file.name }}
            </span>
            <span class="text-[10px] font-mono text-gray-500 shrink-0">
              {{ formatFileSize(file.size) }}
            </span>
            <button
              type="button"
              class="p-1 rounded text-gray-400 hover:bg-gray-200 hover:text-gray-700 transition-colors"
              aria-label="Quitar archivo"
              @click="removeFile(index)"
            >
              <span class="material-symbols-outlined text-base">close</span>
            </button>
          </li>
        </ul>
      </div>

      <div class="mt-6 pt-4">
        <input
          ref="fileInputRef"
          type="file"
          class="hidden"
          :accept="acceptAttribute"
          :multiple="selectedDetail && selectedDetail.maxFiles > 1"
          @change="onFileChange"
        />
        <button
          type="button"
          class="w-full btn-gradient text-white font-semibold py-2.5 px-4 rounded-md shadow-md transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed disabled:pointer-events-none"
          :disabled="isUploadButtonDisabled"
          @click="openFilePicker"
        >
          <span class="material-symbols-outlined text-lg">cloud_upload</span>
          <span class="text-xs uppercase tracking-wider">Subir Archivo</span>
        </button>
      </div>
    </div>
  </div>
</template>
