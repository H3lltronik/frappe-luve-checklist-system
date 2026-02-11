<script setup lang="ts">
function exitSystem(): void {
  window.close()
}
</script>

<template>
  <div
    class="min-h-screen flex items-center justify-center p-4 bg-[#F9FAFB]"
    data-testid="invalid-token-view"
  >
    <main
      class="max-w-lg w-full bg-white rounded-2xl shadow-sm border border-slate-200 p-8 md:p-12 text-center"
    >
      <div
        class="mb-8 inline-flex items-center justify-center w-20 h-20 bg-slate-50 rounded-full border border-slate-100"
      >
        <span
          class="text-slate-500 select-none inline-flex items-center justify-center"
          aria-hidden="true"
        >
          <!-- link-slash style: broken link -->
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="1.5"
            stroke-linecap="round"
            stroke-linejoin="round"
            class="w-10 h-10"
          >
            <path d="M9.17 14.83a4 4 0 0 1 5.66-5.66" />
            <path d="M14.83 9.17a4 4 0 0 1-5.66 5.66" />
            <path d="M5.64 5.64a10 10 0 0 1 12.72 12.72" />
            <path d="M18.36 18.36a10 10 0 0 1-12.72-12.72" />
            <line x1="4" y1="4" x2="20" y2="20" />
          </svg>
        </span>
      </div>
      <h1
        class="text-2xl md:text-3xl font-bold text-slate-900 mb-4 tracking-tight"
      >
        Acceso No Válido
      </h1>
      <p
        class="text-slate-600 mb-10 leading-relaxed max-w-sm mx-auto"
      >
        El enlace de acceso proporcionado no es válido o ha sido revocado. Por
        razones de seguridad, no puede continuar con el proceso.
      </p>
      <div class="flex justify-center">
        <button
          type="button"
          class="bg-slate-900 hover:bg-slate-800 text-white font-semibold py-3.5 px-8 rounded-lg transition-colors w-full sm:w-auto min-w-[240px] uppercase tracking-wider text-sm"
          @click="exitSystem"
        >
          Salir del sistema
        </button>
      </div>
      <div class="mt-12 pt-8 border-t border-slate-50">
        <p class="text-xs text-slate-400">
          Si cree que esto es un error, por favor contacte al emisor del enlace
          original.
        </p>
      </div>
    </main>
  </div>
</template>
