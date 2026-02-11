<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import StartAcceptanceForm from '@/features/checklist/components/StartAcceptanceForm.vue'
import { useChecklistStore } from '@/features/checklist/stores/checklist.store'

const router = useRouter()
const store = useChecklistStore()
const clientName = computed(() => store.userInfo.name)
const companyLogoUrl = computed(() => store.companyInfo.logoUrl)
const bannerImg = computed(() => store.companyInfo.bannerImg)
const formRef = ref<InstanceType<typeof StartAcceptanceForm> | null>(null)
const canContinue = ref(false)

onMounted(() => {
  if (!store.accessToken) {
    void router.replace({ name: 'invalid_token' })
  }
})

function continueToUpload(): void {
  formRef.value?.submit()
}

function onFormContinue(): void {
  router.push({ name: 'upload_zone' })
}
</script>

<template>
  <div class="flex w-full min-h-screen h-full bg-white">
    <template v-if="store.accessToken">
      <!-- Left: content + form -->
      <div class="w-full md:w-1/2 h-full flex flex-col items-center justify-center p-12 bg-white relative">
        <div class="w-full max-w-md flex flex-col items-center">
          <div class="text-center mb-10">
            <span class="text-xs font-bold tracking-[0.3em] text-gray-400 uppercase block mb-3">
              WELCOME TO
            </span>
            <div class="flex items-center justify-center mb-4">
              <img
                v-if="companyLogoUrl"
                :src="companyLogoUrl"
                alt="Logo"
                class="max-h-56 w-auto object-contain"
              />
            </div>
            <p class="text-sm text-gray-400 font-medium">
              Bienvenido al sistema de recopilación de archivos.
            </p>
          </div>

          <div class="w-full mb-8">
            <div class="relative group">
              <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <span
                  class="material-symbols-outlined text-gray-400 text-xl group-focus-within:text-primary transition-colors"
                >
                  person
                </span>
              </div>
              <input
                type="text"
                readonly
                :value="clientName"
                class="block w-full pl-12 pr-4 py-4 border border-gray-200 rounded-full text-gray-700 font-medium text-base bg-white focus:outline-none focus:ring-2 focus:ring-primary/10 focus:border-primary/30 transition-all"
              />
            </div>
          </div>

          <StartAcceptanceForm
            ref="formRef"
            @update:can-continue="canContinue = $event"
            @continue="onFormContinue"
          />
          <button
            type="button"
            class="w-full action-button text-white font-bold py-4 rounded-full shadow-lg uppercase tracking-widest text-sm disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:transform-none disabled:hover:shadow-lg"
            :disabled="!canContinue"
            @click="continueToUpload"
          >
            CONTINUAR
          </button>
        </div>
      </div>

      <!-- Right: background image + overlay (hidden on small screens) -->
      <div
        v-if="bannerImg"
        class="hidden md:block md:w-1/2 h-full relative overflow-hidden bg-cover bg-center bg-no-repeat"
        :style="{ backgroundImage: `url(${bannerImg})` }"
      >
      </div>
    </template>
    <template v-else>
      <div class="w-full min-h-screen flex items-center justify-center bg-white">
        <p class="text-gray-500">Redirigiendo...</p>
      </div>
    </template>
  </div>
</template>
