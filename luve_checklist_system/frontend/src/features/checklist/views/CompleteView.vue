<script setup lang="ts">
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'

const router = useRouter()
const { totalCount } = storeToRefs(useChecklistStore())

const companyName = 'Patito Inc'
const userEmail = 'usuario@email.com'
const transactionId = 'TRX-884920-2023'

function exit(): void {
  router.push({ name: 'home' })
}
</script>

<template>
  <div class="relative flex flex-col w-full h-full min-h-0 overflow-hidden">
    <!-- Background: full viewport width (Completed uses darker overlay) -->
    <div class="fixed inset-0 bg-nature z-0" aria-hidden="true" />
    <div class="fixed inset-0 bg-overlay-dim z-10" aria-hidden="true" />

    <!-- Content: only the card is constrained -->
    <div class="relative z-20 flex flex-col flex-1 w-full items-center justify-center px-4 py-6 overflow-y-auto">
      <div class="w-full max-w-[680px] flex justify-center items-center">
        <div
          class="glass-panel w-full max-w-[680px] rounded-2xl px-6 py-6 flex flex-col items-center text-center shadow-2xl"
        >
          <div class="mb-4">
            <div
              class="w-14 h-14 rounded-full bg-green-500 flex items-center justify-center shadow-lg shadow-green-500/30"
            >
              <span class="material-icons text-white text-3xl">check</span>
            </div>
          </div>

          <h1 class="text-2xl md:text-3xl font-extrabold text-slate-900 mb-2 tracking-tight">
            ¡Documentación enviada con éxito!
          </h1>
          <p class="text-base text-slate-600 mb-5 max-w-lg mx-auto">
            Hemos recibido todos tus archivos correctamente.
          </p>

          <div
            class="w-full bg-slate-50 rounded-xl py-3 px-4 mb-5 border border-slate-100 text-left"
          >
            <p class="text-slate-600 text-sm leading-relaxed text-center">
              Hemos enviado un resumen a
              <span class="font-bold text-slate-800">{{ userEmail }}</span>
              y a la empresa
              <span class="font-bold text-brand-red">{{ companyName }}</span>.
            </p>
          </div>

          <div class="w-full mb-6">
            <div class="flex justify-between items-center mb-2">
              <span class="text-xs font-bold text-slate-500 uppercase tracking-wider">
                Progreso de carga
              </span>
              <span class="text-sm font-semibold text-slate-700">
                {{ totalCount }} de {{ totalCount }}
                <span class="text-slate-500 font-normal">documentos cargados</span>
              </span>
            </div>
            <div class="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
              <div class="bg-brand-gradient h-2 rounded-full w-full" />
            </div>
          </div>

          <div class="w-full flex justify-center">
            <button
              type="button"
              class="bg-white border-2 border-brand-red hover:bg-rose-50 text-brand-red font-bold py-3 px-8 rounded-xl transition-all w-full sm:w-auto min-w-[160px] shadow-sm"
              @click="exit"
            >
              Salir
            </button>
          </div>

          <div class="mt-5 pt-3 border-t border-slate-100 w-full">
            <p class="text-[11px] text-slate-400 font-mono tracking-wide">
              ID de Transacción: {{ transactionId }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
