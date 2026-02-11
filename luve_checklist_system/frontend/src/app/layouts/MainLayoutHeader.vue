<script setup lang="ts">
import { storeToRefs } from 'pinia'
import Popover from '@/components/Popover.vue'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'

const { userInfo, companyInfo } = storeToRefs(useChecklistStore())
</script>

<template>
  <header class="border-b border-gray-200 bg-white sticky top-0 z-50">
    <div class="main-container h-16 px-4 sm:px-6 flex items-center justify-between">
      <div class="flex items-center gap-2">
        <template v-if="companyInfo.logoUrl">
          <img
            :src="companyInfo.logoUrl"
            alt="Company logo"
            class="h-10 w-auto max-w-[140px] object-contain object-left"
          />
        </template>
        <template v-else>
          <div class="bg-primary w-8 h-8 rounded flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl font-bold">
              account_balance_wallet
            </span>
          </div>
          <span class="text-sm font-bold tracking-tight uppercase text-gray-900">
            Credito<span class="text-primary">Revolvente</span>
          </span>
        </template>
      </div>

      <div class="flex items-center gap-4">
        <!-- Desktop: nombre + ID visibles -->
        <div class="hidden sm:flex flex-col items-end">
          <span class="text-xs font-semibold text-gray-900">{{ userInfo.name }}</span>
          <span class="text-[10px] font-mono text-gray-500 uppercase tracking-wider">
            Agent ID: 884920
          </span>
        </div>

        <!-- Avatar: en móvil actúa como trigger del popover (nombre oculto) -->
        <Popover>
          <template #trigger>
            <div
              class="h-9 w-9 rounded-full bg-gray-100 border border-gray-200 overflow-hidden ring-2 ring-primary/10 cursor-pointer flex items-center justify-center"
            >
              <img
                v-if="userInfo.avatarUrl"
                alt="User avatar"
                class="w-full h-full object-cover"
                :src="userInfo.avatarUrl"
              />
              <span
                v-else
                class="material-symbols-outlined text-gray-400 text-2xl"
              >
                person
              </span>
            </div>
          </template>
          <template #panel>
            <div class="px-4 py-3 text-left">
              <p class="text-sm font-semibold text-gray-900">{{ userInfo.name }}</p>
              <p class="text-xs font-mono text-gray-500 uppercase tracking-wider mt-0.5">
                Agent ID: 884920
              </p>
            </div>
          </template>
        </Popover>
      </div>
    </div>
  </header>
</template>
