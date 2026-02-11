<script setup lang="ts">
import type { ChecklistRequirement, RequirementDetailPayload } from '../types'
import { TransitionRoot, TransitionChild } from '@/lib/headless'
import RequirementDetailContent from './RequirementDetailContent.vue'

const props = defineProps<{
  selectedRequirement: ChecklistRequirement | null
  selectedDetail: RequirementDetailPayload | null
}>()

const emit = defineEmits<{
  close: []
}>()

function onClose(): void {
  emit('close')
}

const showSidebar = () => Boolean(props.selectedDetail)
</script>

<template>
  <!-- Desktop (lg+): sidebar in flow -->
  <aside
    v-if="showSidebar()"
    class="hidden lg:flex lg:w-full lg:max-w-[400px] lg:flex-col lg:bg-white lg:overflow-y-auto custom-scrollbar lg:border-l lg:border-gray-200 shrink-0"
  >
    <RequirementDetailContent
      :selected-requirement="selectedRequirement"
      :selected-detail="selectedDetail"
    />
  </aside>

  <!-- Mobile/tablet: overlay with slide panel (z-[60] above header z-50) -->
  <Teleport to="body">
    <TransitionRoot
      :show="showSidebar()"
      as="div"
      class="fixed inset-0 z-[60] lg:hidden"
      role="dialog"
      aria-modal="true"
      aria-label="Detalle del requerimiento"
      enter="transition-opacity duration-200 ease-out"
      enter-from="opacity-0"
      enter-to="opacity-100"
      leave="transition-opacity duration-200 ease-in"
      leave-from="opacity-100"
      leave-to="opacity-0"
    >
      <TransitionChild
        as="div"
        class="absolute inset-0 bg-black/40"
        aria-hidden="true"
        enter="transition-opacity duration-200 ease-out"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="transition-opacity duration-200 ease-in"
        leave-from="opacity-100"
        leave-to="opacity-0"
        @click="onClose"
      />
      <TransitionChild
        as="div"
        class="absolute right-0 top-0 bottom-0 w-full max-w-[400px] bg-white shadow-xl flex flex-col overflow-y-auto custom-scrollbar"
        enter="transition duration-200 ease-out transform"
        enter-from="translate-x-full"
        enter-to="translate-x-0"
        leave="transition duration-200 ease-in transform"
        leave-from="translate-x-0"
        leave-to="translate-x-full"
      >
        <div class="relative">
          <button
            type="button"
            class="absolute top-4 right-4 p-2 rounded-full text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors z-10"
            aria-label="Cerrar"
            @click="onClose"
          >
            <span class="material-symbols-outlined text-xl">close</span>
          </button>
          <RequirementDetailContent
            :selected-requirement="selectedRequirement"
            :selected-detail="selectedDetail"
          />
        </div>
      </TransitionChild>
    </TransitionRoot>
  </Teleport>
</template>
