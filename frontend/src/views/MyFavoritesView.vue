<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel list-shell">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="section-head"><h2>{{ title }}</h2></div>
        <div class="list-grid" v-if="items.length">
          <button v-if="isPostMode" class="post-card dynamic-post-card" v-for="item in items" :key="item.id" @click="goPost(item.id)">
            <div class="dynamic-post-body">
              <strong>{{ item.user.username }}</strong>
              <p class="clamp-3">{{ item.content }}</p>
            </div>
            <div class="post-image-grid" v-if="item.images?.length">
              <div class="grid-item" v-for="(image, index) in visibleImages(item.images)" :key="`${item.id}-${index}`">
                <img :src="image" :alt="item.content" />
                <div v-if="index === 3 && item.images.length > 4" class="more-mask">+{{ item.images.length - 3 }}</div>
              </div>
            </div>
          </button>
          <button v-else class="course-card" v-for="item in items" :key="item.id" @click="goCourse(item.id)">
            <img :src="item.thumbnail" :alt="item.title" />
            <div><strong>{{ item.title }}</strong><p class="muted">{{ item.duration }} · {{ item.level }}</p></div>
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
const mode = computed(() => route.params.mode || 'posts')
const isPostMode = computed(() => mode.value === 'posts')
const title = computed(() => isPostMode.value ? '收藏动态' : '收藏课程')
const emptyText = computed(() => isPostMode.value ? '还没有收藏动态' : '还没有收藏课程')
const visibleImages = (images) => images.slice(0, 4)
const goPost = (id) => router.push(`/community/post/${id}`)
const goCourse = (id) => router.push(`/learn/course/${id}`)
onMounted(async () => { items.value = (await api.get(isPostMode.value ? '/api/community/posts/favorited/' : '/api/learn/courses/my-collections/')).data })
</script>

<style scoped>
.list-shell { padding: 16px; background: #fff; }
.nav-back { border: none; background: transparent; display: inline-flex; align-items: center; gap: 4px; color: #2f3b4b; padding: 0; }
.nav-back span { font-size: 1.6rem; line-height: 1; }
.nav-back em { font-style: normal; font-size: .92rem; }
.list-grid { display: grid; gap: 12px; margin-top: 14px; }
.dynamic-post-card,.course-card { border: 1px solid var(--line); background: #f8fafc; border-radius: 18px; text-align: left; }
.dynamic-post-card { width: 100%; padding: 0; overflow: hidden; }
.dynamic-post-body { padding: 14px 14px 0; }
.dynamic-post-body p { margin: 8px 0 0; line-height: 1.65; }
.post-image-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 14px; }
.grid-item { position: relative; }
.post-image-grid img { width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 16px; }
.more-mask { position: absolute; inset: 0; border-radius: 16px; background: rgba(12, 18, 28, .42); color: #fff; display: grid; place-items: center; font-size: 1.4rem; font-weight: 700; }
.clamp-3 { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.course-card { display: grid; grid-template-columns: 88px 1fr; gap: 12px; align-items: center; padding: 14px; }
.course-card img { width: 88px; height: 66px; object-fit: cover; border-radius: 14px; }
</style>
