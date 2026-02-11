<script setup lang="ts">
import { ref, computed, watch } from 'vue'

const emit = defineEmits<{
  continue: []
  'update:canContinue': [value: boolean]
}>()

const privacyAccepted = ref(false)
const termsAccepted = ref(false)

const canContinue = computed(() => privacyAccepted.value && termsAccepted.value)

watch(
  canContinue,
  (value) => {
    emit('update:canContinue', value)
  },
  { immediate: true }
)

function submit(): void {
  if (!canContinue.value) return
  emit('continue')
}

defineExpose({
  submit,
  canContinue,
})
</script>

<template>
  <form class="w-full space-y-4 mb-10" @submit.prevent="submit">
    <div class="flex items-center gap-3">
      <input
        id="privacy"
        v-model="privacyAccepted"
        type="checkbox"
        class="custom-checkbox"
      />
      <label class="text-sm text-gray-500 cursor-pointer select-none" for="privacy">
        He leído y acepto el
        <a
          href="#"
          class="text-blue-500 hover:text-blue-600 font-semibold underline decoration-2 underline-offset-2"
          @click.prevent
        >
          Aviso de Privacidad
        </a>
      </label>
    </div>
    <div class="flex items-center gap-3">
      <input
        id="terms"
        v-model="termsAccepted"
        type="checkbox"
        class="custom-checkbox"
      />
      <label class="text-sm text-gray-500 cursor-pointer select-none" for="terms">
        He leído y acepto los
        <a
          href="#"
          class="text-blue-500 hover:text-blue-600 font-semibold underline decoration-2 underline-offset-2"
          @click.prevent
        >
          Términos y Condiciones
        </a>
      </label>
    </div>
  </form>
</template>
