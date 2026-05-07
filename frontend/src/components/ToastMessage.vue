<template>
  <div v-if="show" class="toast">{{ message }}</div>
</template>

<script setup>
defineProps({
  show: Boolean,
  message: {
    type: String,
    default: ''
  }
})
</script>
