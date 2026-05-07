<template>
  <div class="hero-card glass-panel">
    <div>
      <p class="kicker">{{ kicker }}</p>
      <h1>{{ title }}</h1>
      <p class="muted description">{{ description }}</p>
    </div>
    <div class="badge-stack">
      <span v-for="badge in badges" :key="badge" class="badge">{{ badge }}</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  kicker: String,
  title: String,
  description: String,
  badges: {
    type: Array,
    default: () => []
  }
})
</script>

<style scoped>
.hero-card {
  padding: 24px;
  display: grid;
  gap: 18px;
  background:
    radial-gradient(circle at top right, rgba(255, 122, 24, 0.2), transparent 30%),
    radial-gradient(circle at bottom left, rgba(94, 242, 199, 0.16), transparent 28%),
    var(--panel-strong);
}

h1 {
  margin: 8px 0 10px;
  font-size: clamp(1.8rem, 5vw, 3rem);
  line-height: 1.06;
}

.description {
  max-width: 720px;
}

.badge-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.badge {
  padding: 9px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--line);
}
</style>
