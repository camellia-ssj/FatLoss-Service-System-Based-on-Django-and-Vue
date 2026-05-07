<template>
  <div class="bottom-nav-shell">
    <nav class="bottom-nav">
      <RouterLink
        v-for="item in items"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :class="{ active: route.path === item.to || route.path.startsWith(item.to + '/') }"
      >
        <span class="icon-wrap">
          <!-- 首页 Home -->
          <svg v-if="item.id === 'home'" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 10.5L12 3l9 7.5" />
            <path d="M5 9.5V19a1 1 0 001 1h3.5v-5a1.5 1.5 0 013 0v5H16a1 1 0 001-1V9.5" />
          </svg>
          <!-- 课程 Courses / Play -->
          <svg v-else-if="item.id === 'learn'" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="4" width="18" height="14" rx="2" />
            <polygon points="10,8.5 16,11 10,13.5" fill="currentColor" stroke="none" />
            <line x1="8" y1="21" x2="16" y2="21" />
            <line x1="12" y1="18" x2="12" y2="21" />
          </svg>
          <!-- 动态 Community / Compass -->
          <svg v-else-if="item.id === 'community'" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="9" />
            <polygon points="16.5,7.5 14,14 7.5,16.5 10,10" fill="currentColor" stroke="none" opacity="0.25" />
            <polygon points="16.5,7.5 14,14 7.5,16.5 10,10" />
            <circle cx="12" cy="12" r="1.2" fill="currentColor" />
          </svg>
          <!-- 商城 Shop / Bag -->
          <svg v-else-if="item.id === 'shop'" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M6 6h12l1.5 13H4.5L6 6z" />
            <path d="M9 6V5a3 3 0 016 0v1" />
            <line x1="9" y1="10" x2="9" y2="11" />
            <line x1="15" y1="10" x2="15" y2="11" />
          </svg>
          <!-- 我的 Me / User -->
          <svg v-else-if="item.id === 'me'" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="8.5" r="4" />
            <path d="M4 20c0-3.3 3.6-6 8-6s8 2.7 8 6" />
          </svg>
        </span>
        <span class="label">{{ item.label }}</span>
      </RouterLink>
    </nav>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()

const items = [
  { to: '/dashboard', label: '首页', id: 'home' },
  { to: '/learn', label: '课程', id: 'learn' },
  { to: '/community', label: '动态', id: 'community' },
  { to: '/shop', label: '商城', id: 'shop' },
  { to: '/me', label: '我的', id: 'me' }
]
</script>

<style scoped>
.bottom-nav-shell {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  justify-content: center;
  padding: 0 12px 10px;
  background: linear-gradient(180deg, rgba(246, 247, 251, 0) 0%, rgba(246, 247, 251, 0.92) 32%, #f6f7fb 100%);
  z-index: 40;
}

.bottom-nav {
  width: min(560px, 100%);
  height: 72px;
  padding: 10px 8px;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  background: #ffffff;
  border: 1px solid #edf0f5;
  border-radius: 26px;
  box-shadow: 0 18px 36px rgba(15, 23, 42, 0.1);
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
  color: #9aa2af;
  gap: 4px;
  transition: 0.2s ease;
}

.icon-wrap {
  width: 28px;
  height: 28px;
  border-radius: 12px;
  display: grid;
  place-items: center;
}

.nav-item.active {
  color: #1db954;
  font-weight: 600;
}

.nav-item.active .icon-wrap {
  background: #edf9f1;
}

.icon {
  width: 22px;
  height: 22px;
}

.label {
  font-size: 0.72rem;
}
</style>
