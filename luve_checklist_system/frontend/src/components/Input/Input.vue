<script setup lang="ts">
interface Props {
  modelValue?: string
  placeholder?: string
  type?: string
  disabled?: boolean
}

withDefaults(defineProps<Props>(), {
  modelValue: '',
  placeholder: '',
  type: 'text',
  disabled: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

function onInput(e: Event): void {
  const target = e.target as HTMLInputElement
  emit('update:modelValue', target.value)
}
</script>

<template>
  <div
    class="flex items-center gap-2 rounded border border-gray-200 bg-white shadow-sm transition-colors focus-within:border-primary focus-within:ring-2 focus-within:ring-primary/20"
    :class="{ 'opacity-60 pointer-events-none': disabled }"
  >
    <div
      v-if="$slots.icon"
      class="flex items-center justify-center shrink-0 pl-3 text-gray-400"
      aria-hidden
    >
      <slot name="icon" />
    </div>
    <input
      :value="modelValue"
      :type="type"
      :placeholder="placeholder"
      :disabled="disabled"
      class="min-w-0 flex-1 bg-transparent py-2 text-sm text-gray-900 placeholder:text-gray-400 focus:outline-none"
      :class="$slots.icon ? 'pr-3 pl-0' : 'px-3'"
      @input="onInput"
    />
  </div>
</template>
