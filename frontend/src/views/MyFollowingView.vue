<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel list-shell">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="section-head"><h2>{{ title }}</h2></div>
        <div class="list-grid" v-if="items.length">
          <button class="list-card" v-for="item in items" :key="item.id" @click="goUser(item.id)">
            <div class="avatar small" :style="avatarStyle(item.avatar)"><span v-if="!item.avatar">{{ item.name?.slice(0, 1) || 'U' }}</span></div>
            <div>
              <strong>{{ item.name }}</strong>
              <p class="muted">{{ item.bio || '这个人还没有简介' }}</p>
            </div>
          </button>
        </div>
        <div v-else class="empty-state">{{ emptyText }}</div>
      </section>
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'

const route = useRoute()
const router = useRouter()
const items = ref([])
const type = computed(() => route.params.type || 'following')
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}
const goUser = (id) => router.push(`/community/user/${id}`)
const titleMap = { following: '我的关注', followers: '我的粉丝', mutuals: '我的互关' }
const emptyMap = { following: '还没有关注任何人', followers: '还没有粉丝', mutuals: '还没有互关用户' }
const apiMap = { following: '/api/community/following/', followers: '/api/community/followers/', mutuals: '/api/community/mutuals/' }
const title = computed(() => titleMap[type.value] || '我的关注')
const emptyText = computed(() => emptyMap[type.value] || '暂无数据')
onMounted(async () => { items.value = (await api.get(apiMap[type.value] || apiMap.following)).data })
</script>

<style scoped>
.list-shell { padding: 16px; background: #fff; }
.nav-back { border: none; background: transparent; display: inline-flex; align-items: center; gap: 4px; color: #2f3b4b; padding: 0; }
.nav-back span { font-size: 1.6rem; line-height: 1; }
.nav-back em { font-style: normal; font-size: .92rem; }
.list-grid { display: grid; gap: 12px; margin-top: 14px; }
.list-card,.section-head { display: flex; gap: 12px; align-items: center; }
.list-card { border: 1px solid var(--line); background: #f8fafc; border-radius: 16px; padding: 14px; text-align: left; }
.small { width: 48px; height: 48px; border-radius: 16px; background: linear-gradient(180deg,#dcfce7,#bbf7d0); background-size: cover; background-position: center; display: grid; place-items: center; color: #15803d; font-weight: 700; flex: 0 0 48px; }
</style>
