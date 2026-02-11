<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'
import { RequirementStatus } from '@/features/checklist/types'
import { formatFileSize } from '@/utils/file-size'
import RequirementFilters from '../components/RequirementFilters.vue'
import RequirementDetailSidebar from '../components/RequirementDetailSidebar.vue'

const checklist = useChecklistStore()
const { filteredRequirements, selectedRequirementId, selectedRequirement } = storeToRefs(checklist)

function selectRequirement(id: string): void {
  checklist.setSelectedRequirementId(id)
}

function clearSelection(): void {
  checklist.setSelectedRequirementId(null)
}

const selectedDetail = computed(() => {
  const r = selectedRequirement.value
  if (!r) return null
  return {
    title: r.name,
    specification: r.description,
    maxFiles: r.maxFiles,
    maxSize: r.maxSize,
    allowedFormats: r.mimeTypes,
  }
})
</script>

<template>
  <div class="flex flex-1 overflow-hidden flex-col lg:flex-row">
    <div class="flex-1 flex flex-col bg-white border-x border-gray-200 overflow-hidden min-w-0">
      <div class="p-4 sm:p-6 lg:p-8 pb-4">
        <div class="mb-2 max-w-3xl">
          <h1 class="text-xl sm:text-2xl font-bold tracking-tight text-gray-900">
            Crédito Revolvente
          </h1>
          <p class="text-sm text-gray-500 mt-2">
            Para su tramite de crédito revolvente se requieren los siguientes archivos. Asegúrese
            de cumplir con todos los requisitos listados.
          </p>
        </div>
      </div>

      <div class="px-4 sm:px-6 lg:px-8 pb-4">
        <RequirementFilters class="mb-4" />

        <div
          class="grid grid-cols-12 gap-2 sm:gap-4 px-3 sm:px-4 py-3 border-b border-gray-200 text-[10px] font-bold text-gray-500 uppercase tracking-wider bg-gray-50/80 rounded-t-lg min-w-[480px]"
        >
          <div class="col-span-5 sm:col-span-6">Requirement Name</div>
          <div class="col-span-2 text-center">Files</div>
          <div class="col-span-2 text-center">Capacity</div>
          <div class="col-span-3 sm:col-span-2 text-right">Status</div>
        </div>
      </div>

      <div class="flex-1 overflow-auto custom-scrollbar px-4 sm:px-6 lg:px-8">
        <div class="space-y-1 pb-10 min-w-[480px]">
          <button
            v-for="req in filteredRequirements"
            :key="req.id"
            type="button"
            class="w-full grid grid-cols-12 gap-2 sm:gap-4 px-3 sm:px-4 py-4 sm:py-5 rounded-md border border-transparent items-center cursor-pointer transition-all hover:shadow-sm text-left"
            :class="selectedRequirementId === req.id ? 'selected-row' : 'data-row border-b border-gray-200/40'"
            @click="selectRequirement(req.id)"
          >
            <div class="col-span-5 sm:col-span-6 min-w-0">
              <p class="text-sm font-semibold text-gray-900 truncate">{{ req.name }}</p>
              <p class="text-[11px] text-gray-500 mt-0.5 line-clamp-2">{{ req.description }}</p>
            </div>
            <div class="col-span-2 text-center">
              <span class="text-xs font-medium text-gray-900">
                {{ req.maxFiles }} {{ req.maxFiles === 1 ? 'File' : 'Files' }}
              </span>
            </div>
            <div class="col-span-2 text-center">
              <span class="text-xs font-mono text-gray-900/80">{{ formatFileSize(req.maxSize) }}</span>
            </div>
            <div class="col-span-3 sm:col-span-2 text-right">
              <span
                class="text-[10px] font-bold px-2.5 py-1 rounded border shadow-sm"
                :class="
                  req.status === RequirementStatus.READY
                    ? 'text-emerald-700 bg-emerald-50 border-emerald-200'
                    : 'text-orange-700 bg-orange-50 border-orange-200'
                "
              >
                {{ req.status }}
              </span>
            </div>
          </button>
        </div>
      </div>
    </div>

    <RequirementDetailSidebar
      :selected-requirement="selectedRequirement"
      :selected-detail="selectedDetail"
      @close="clearSelection"
    />
  </div>
</template>
