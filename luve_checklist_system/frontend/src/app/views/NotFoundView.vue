<script setup lang="ts">
</script>

<template>
  <div
    class="min-h-screen flex items-center justify-center p-6 bg-[#F3F4F6]"
    data-testid="not-found-view"
  >
    <div class="max-w-2xl w-full text-center">
      <div class="mb-6 flex justify-center">
        <span
          class="inline-flex items-center justify-center w-16 h-16 text-slate-300 select-none"
          aria-hidden="true"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="currentColor"
            class="w-14 h-14"
          >
            <path
              fill-rule="evenodd"
              d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12zM12 8.25a.75.75 0 01.75.75v3.75a.75.75 0 01-1.5 0V9a.75.75 0 01.75-.75zm0 8.25a.75.75 0 100-1.5.75.75 0 000 1.5z"
              clip-rule="evenodd"
            />
          </svg>
        </span>
      </div>
      <h1
        class="text-[120px] md:text-[180px] font-black text-slate-800 leading-none tracking-tighter mb-4"
      >
        404
      </h1>
      <h2 class="text-3xl md:text-4xl font-bold text-slate-900 mb-4">
        Página no encontrada
      </h2>
      <p
        class="text-lg md:text-xl text-slate-600 mb-10 max-w-lg mx-auto leading-relaxed"
      >
        Lo sentimos, la página que buscas no existe o no tienes permiso para
        verla.
      </p>
      <div class="mt-20">
        <div class="h-px w-16 bg-slate-300 mx-auto" />
      </div>
    </div>
  </div>
</template>
