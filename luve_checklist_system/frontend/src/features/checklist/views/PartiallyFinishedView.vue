<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'
import { RequirementStatus } from '@/features/checklist/types'

const router = useRouter()
const { completedCount, totalCount, requirements } = storeToRefs(useChecklistStore())

const companyName = 'Patito Inc'
const userEmail = 'usuario@email.com'
const transactionId = 'TRX-884920-2023'

const loadedCount = computed(() => completedCount.value)
const pendingDocuments = computed(() =>
  requirements.value.filter((r) => r.status === RequirementStatus.PENDING).map((r) => r.name)
)

const progressPercent = totalCount.value > 0 ? (loadedCount.value / totalCount.value) * 100 : 0

function goToUpload(): void {
  router.push({ name: 'upload_zone' })
}

function exit(): void {
  router.push({ name: 'home' })
}
</script>

<template>
  <div class="relative flex flex-col w-full h-full min-h-0 overflow-hidden">
    <!-- Background: full viewport width, no max-width -->
    <div class="fixed inset-0 bg-nature z-0" aria-hidden="true" />
    <div
      class="fixed inset-0 bg-slate-900/30 z-10 backdrop-blur-[2px]"
      aria-hidden="true"
    />

    <!-- Content: only the card is constrained (max-w), area is full width -->
    <div class="relative z-20 flex flex-col flex-1 w-full items-center justify-center px-4 py-6 overflow-y-auto">
      <div class="w-full max-w-2xl flex justify-center items-center">
        <div
          class="glass-panel w-full max-w-2xl rounded-2xl px-6 py-6 text-center relative overflow-hidden shadow-2xl"
        >
          <!-- Decorative blurs (smaller, less intrusive) -->
          <div
            class="absolute -top-16 -right-16 w-40 h-40 bg-red-500/10 rounded-full blur-[60px] pointer-events-none"
            aria-hidden="true"
          />
          <div
            class="absolute -bottom-16 -left-16 w-40 h-40 bg-orange-400/10 rounded-full blur-[60px] pointer-events-none"
            aria-hidden="true"
          />

          <div class="relative z-10 flex flex-col items-center">
            <div
              class="bg-red-50 p-3 rounded-full mb-4 ring-4 ring-red-50/50 shadow-sm"
            >
              <span class="material-symbols-outlined text-brand-red text-4xl">
                info
              </span>
            </div>

            <h1 class="text-2xl font-extrabold text-slate-900 mb-2 tracking-tight">
              Envío parcial realizado
            </h1>
            <p class="text-base text-slate-600 font-medium mb-4 max-w-md mx-auto">
              Has avanzado en tu trámite, pero aún faltan documentos por adjuntar.
            </p>

            <div
              class="text-slate-500 mb-4 text-sm max-w-lg mx-auto leading-relaxed bg-slate-50/80 py-2.5 px-4 rounded-xl border border-slate-100/80"
            >
              Hemos enviado un resumen a
              <span class="font-bold text-slate-700">{{ userEmail }}</span>
              y a <span class="font-bold text-brand-red">{{ companyName }}</span>.
            </div>

            <!-- Progress block: more compact -->
            <div
              class="w-full bg-slate-50/50 rounded-xl p-4 border border-slate-100 mb-5 text-left"
            >
              <div class="flex justify-between items-center mb-2">
                <span
                  class="text-xs font-bold text-slate-500 uppercase tracking-wide"
                >
                  Progreso de carga
                </span>
                <span class="text-sm font-bold text-brand-red">
                  {{ loadedCount }} de {{ totalCount }}
                  <span class="text-xs font-normal text-slate-400">documentos</span>
                </span>
              </div>
              <div class="w-full bg-slate-200 rounded-full h-1.5 mb-4">
                <div
                  class="bg-brand-gradient h-1.5 rounded-full transition-all duration-1000 ease-out shadow-md shadow-red-500/30"
                  :style="{ width: `${progressPercent}%` }"
                />
              </div>
              <h3
                class="text-xs font-bold text-slate-800 mb-2 flex items-center gap-1.5"
              >
                <span class="material-symbols-outlined text-orange-500 text-base">
                  pending
                </span>
                Pendientes
              </h3>
              <ul class="space-y-1.5 pl-0.5">
                <li
                  v-for="doc in pendingDocuments"
                  :key="doc"
                  class="flex items-center gap-2.5 text-slate-600 text-sm group"
                >
                  <div
                    class="w-1 h-1 rounded-full bg-slate-300 group-hover:bg-brand-red transition-colors shrink-0"
                  />
                  {{ doc }}
                </li>
              </ul>
            </div>

            <div class="flex w-full gap-3">
              <button
                type="button"
                class="flex-1 px-4 py-3 rounded-xl border-2 border-slate-200 text-slate-600 font-bold text-sm hover:bg-slate-50 hover:border-slate-300 hover:text-slate-800 transition-all focus:ring-4 focus:ring-slate-100"
                @click="exit"
              >
                Salir
              </button>
              <button
                type="button"
                class="flex-[2] px-4 py-3 rounded-xl bg-brand-gradient text-white font-bold text-sm hover:opacity-90 transition-all shadow-lg shadow-red-500/20 flex justify-center items-center gap-2 group hover:-translate-y-0.5"
                @click="goToUpload"
              >
                <span>Subir pendientes ahora</span>
                <span
                  class="material-icons text-lg group-hover:translate-x-1 transition-transform"
                >
                  arrow_forward
                </span>
              </button>
            </div>

            <div class="mt-5 pt-3 border-t border-slate-100 w-full">
              <p class="text-[11px] text-slate-400 font-mono">
                ID: {{ transactionId }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
