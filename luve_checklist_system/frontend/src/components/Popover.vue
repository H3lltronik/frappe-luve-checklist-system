<script setup lang="ts">
import {
  Popover as HeadlessPopover,
  PopoverButton,
  PopoverPanel,
  TransitionRoot,
} from '@headlessui/vue'
</script>

<template>
  <HeadlessPopover v-slot="{ open }" class="relative">
    <PopoverButton
      class="inline-flex items-center justify-center focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 focus-visible:ring-offset-2 rounded-full"
    >
      <slot name="trigger" />
    </PopoverButton>

    <TransitionRoot
      :show="open"
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="opacity-0 translate-y-1"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition duration-100 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 translate-y-1"
    >
      <PopoverPanel
        static
        class="absolute right-0 top-full z-50 mt-2 w-56 origin-top-right rounded-lg bg-white py-2 shadow-lg ring-1 ring-black/5 focus:outline-none"
      >
        <slot name="panel" />
      </PopoverPanel>
    </TransitionRoot>
  </HeadlessPopover>
</template>
