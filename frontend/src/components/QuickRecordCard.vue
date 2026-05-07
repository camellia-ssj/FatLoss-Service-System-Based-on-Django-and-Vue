<template>
  <div class="quick-card glass-panel">
    <div class="top">
      <div>
        <p class="kicker">数据记录</p>
        <h3>{{ title }}</h3>
      </div>
      <span class="emoji">{{ icon }}</span>
    </div>

    <div class="input-row">
      <input v-model="localValue" :placeholder="placeholder" />
      <button class="primary-btn" @click="submit">保存</button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  title: String,
  icon: String,
  placeholder: String
})

const emit = defineEmits(['submit'])
const localValue = ref('')

watch(() => props.title, () => {
  localValue.value = ''
})

const submit = () => {
  emit('submit', localValue.value)
  localValue.value = ''
}
</script>

<style scoped>
.quick-card {
  padding: 18px;
}

.top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

h3 {
  margin: 8px 0 0;
}

.emoji {
  font-size: 1.6rem;
}

.input-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 10px;
}

@media (max-width: 560px) {
  .input-row {
    grid-template-columns: 1fr;
  }
}
</style>
