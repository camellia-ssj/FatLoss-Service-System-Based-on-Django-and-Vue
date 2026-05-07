<template>
  <div class="app-layout page-shell">
    <div class="page-content">
      <slot />
    </div>
    <div class="bottom-nav-guard" />
    <BottomNav />
  </div>
</template>

<script setup>
import BottomNav from './BottomNav.vue'
</script>

<style scoped>
.app-layout {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.page-content {
  width: 100%;
}

.bottom-nav-guard {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: calc(var(--bottom-nav-height) + 26px);
  background: linear-gradient(180deg, rgba(246, 247, 251, 0) 0%, rgba(246, 247, 251, 0.96) 28%, #f6f7fb 100%);
  pointer-events: none;
  z-index: 39;
}
</style>
