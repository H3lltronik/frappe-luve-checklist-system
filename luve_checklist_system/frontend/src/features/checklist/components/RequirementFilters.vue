<script setup lang="ts">
import { storeToRefs } from 'pinia'
import Popover from '@/components/Popover.vue'
import Input from '@/components/Input/Input.vue'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'
import {
  RequirementFilterStatus,
  RequirementSortField,
  SortOrder,
  type RequirementFilterStatus as FilterStatusType,
  type RequirementSortField as SortFieldType,
  type SortOrder as SortOrderType,
} from '@/features/checklist/types'

const checklist = useChecklistStore()
const { requirementsFilter } = storeToRefs(checklist)

function onSearchInput(value: string): void {
  checklist.setSearchQuery(value)
}

const filterOptions: { value: FilterStatusType; label: string }[] = [
  { value: RequirementFilterStatus.ALL, label: 'Todos' },
  { value: RequirementFilterStatus.PENDING, label: 'Pendientes' },
  { value: RequirementFilterStatus.READY, label: 'Listos' },
]

const sortFieldOptions: { value: SortFieldType; label: string }[] = [
  { value: RequirementSortField.NAME, label: 'Nombre' },
  { value: RequirementSortField.STATUS, label: 'Estado' },
  { value: RequirementSortField.FILES, label: 'Archivos' },
]

const sortOrderOptions: { value: SortOrderType; label: string }[] = [
  { value: SortOrder.ASC, label: 'Ascendente' },
  { value: SortOrder.DESC, label: 'Descendente' },
]

function setFilter(value: FilterStatusType): void {
  checklist.setFilterStatus(value)
}

function setSort(field: SortFieldType, order: SortOrderType): void {
  checklist.setSort(field, order)
}
</script>

<template>
  <div class="flex flex-col sm:flex-row sm:items-center sm:justify-end gap-3 pt-4 border-t border-gray-200/50">
    <div class="min-w-0 sm:max-w-[400px]">
      <Input
        :model-value="requirementsFilter.searchQuery"
        placeholder="Buscar por nombre o descripción..."
        @update:model-value="onSearchInput"
      >
        <template #icon>
          <span class="material-symbols-outlined text-lg text-primary">search</span>
        </template>
      </Input>
    </div>
    <div class="flex gap-3 shrink-0">
    <Popover>
      <template #trigger>
        <div
          role="button"
          tabindex="0"
          class="bg-white text-[11px] font-semibold px-4 py-2 rounded border border-gray-200 flex items-center gap-2 text-gray-900 cursor-pointer hover:bg-gray-50 hover:border-gray-300 transition-all shadow-sm"
        >
          <span class="material-symbols-outlined text-base text-primary">filter_alt</span>
          FILTER
          <span
            v-if="requirementsFilter.filterStatus !== RequirementFilterStatus.ALL"
            class="ml-1 px-1.5 py-0.5 rounded text-[10px] bg-primary/10 text-primary"
          >
            {{ filterOptions.find((o) => o.value === requirementsFilter.filterStatus)?.label }}
          </span>
        </div>
      </template>
      <template #panel>
        <div class="px-2 py-1">
          <p class="text-[10px] font-bold text-gray-500 uppercase tracking-wider px-2 py-1.5">
            Estado
          </p>
          <button
            v-for="opt in filterOptions"
            :key="opt.value"
            type="button"
            class="w-full text-left text-sm px-3 py-2 rounded-md transition-colors"
            :class="
              requirementsFilter.filterStatus === opt.value
                ? 'bg-primary/10 text-primary font-semibold'
                : 'text-gray-700 hover:bg-gray-100'
            "
            @click="setFilter(opt.value)"
          >
            {{ opt.label }}
          </button>
        </div>
      </template>
    </Popover>

    <Popover>
      <template #trigger>
        <div
          role="button"
          tabindex="0"
          class="bg-white text-[11px] font-semibold px-4 py-2 rounded border border-gray-200 flex items-center gap-2 text-gray-900 cursor-pointer hover:bg-gray-50 hover:border-gray-300 transition-all shadow-sm"
        >
          <span class="material-symbols-outlined text-base text-primary">sort</span>
          SORT
        </div>
      </template>
      <template #panel>
        <div class="px-2 py-2 max-w-[200px]">
          <p class="text-[10px] font-bold text-gray-500 uppercase tracking-wider px-2 py-1.5">
            Ordenar por
          </p>
          <div class="space-y-1">
            <button
              v-for="opt in sortFieldOptions"
              :key="opt.value"
              type="button"
              class="w-full text-left text-sm px-3 py-2 rounded-md transition-colors flex items-center justify-between"
              :class="
                requirementsFilter.sortField === opt.value
                  ? 'bg-primary/10 text-primary font-semibold'
                  : 'text-gray-700 hover:bg-gray-100'
              "
              @click="setSort(opt.value, requirementsFilter.sortOrder)"
            >
              {{ opt.label }}
            </button>
          </div>
          <p class="text-[10px] font-bold text-gray-500 uppercase tracking-wider px-2 py-1.5 mt-2">
            Orden
          </p>
          <div class="flex gap-1">
            <button
              v-for="opt in sortOrderOptions"
              :key="opt.value"
              type="button"
              class="flex-1 text-xs px-2 py-1.5 rounded border transition-colors"
              :class="
                requirementsFilter.sortOrder === opt.value
                  ? 'bg-primary text-white border-primary'
                  : 'border-gray-200 text-gray-700 hover:bg-gray-50'
              "
              @click="setSort(requirementsFilter.sortField, opt.value)"
            >
              {{ opt.label }}
            </button>
          </div>
        </div>
      </template>
    </Popover>
    </div>
  </div>
</template>
