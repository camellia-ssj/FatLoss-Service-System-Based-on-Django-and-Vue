<template>
  <AppShell>
    <div class="page-stack" v-if="dataLoaded">
      <section class="profile-hero glass-panel">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="hero-main">
          <div class="avatar big-avatar" :style="avatarStyle(user.avatar)">
            <span v-if="!user.avatar">{{ user.username?.slice(0,1) || 'U' }}</span>
          </div>
          <div>
            <h2>{{ user.username }}</h2>
            <p class="muted">{{ user.bio || '这个人还没有简介' }}</p>
          </div>
        </div>
        <div class="stats-row">
          <span>{{ user.posts_count }} 发帖</span>
          <span>{{ user.followers_count }} 粉丝</span>
          <span>{{ user.following_count }} 关注</span>
        </div>
        <button v-if="user.id !== auth.user?.id" class="follow-btn" :class="{ active: user.is_following }" @click="toggleFollow">{{ user.is_following ? '已关注' : '关注' }}</button>
      </section>

      <section class="post-list" v-if="posts.length">
        <article class="post-card glass-panel compact-panel" v-for="post in posts" :key="post.id" @click="goPost(post.id)">
          <p class="post-content">{{ post.content }}</p>
          <div class="post-image-grid" v-if="post.images?.length">
            <img v-for="(image, index) in post.images.slice(0,4)" :key="`${post.id}-${index}`" :src="image" :alt="post.content" />
          </div>
          <div class="meta-row">
            <span>{{ post.time }}</span>
            <span>♥ {{ post.likes }}　★ {{ post.favorites }}</span>
          </div>
        </article>
      </section>
      <div v-else class="empty-state">这个用户还没有发过动态</div>
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import AppShell from '@/components/AppShell.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const user = ref({})
const posts = ref([])
const dataLoaded = ref(false)
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}

const fetchUserHome = async () => {
  const { data } = await api.get(`/api/community/users/${route.params.id}/`)
  user.value = data.user
  posts.value = data.posts
  dataLoaded.value = true
}

const toggleFollow = async () => {
  await api.post(`/api/community/follow/${user.value.id}/`)
  await fetchUserHome()
}

const goPost = (id) => router.push(`/community/post/${id}`)

onMounted(async () => {
  await auth.fetchUser()
  await fetchUserHome()
})
</script>

<style scoped>
.profile-hero,.compact-panel { padding: 16px; background: #fff; }
.nav-back { border: none; background: transparent; display: inline-flex; align-items: center; gap: 4px; color: #2f3b4b; padding: 0; }
.nav-back span { font-size: 1.6rem; line-height: 1; }
.nav-back em { font-style: normal; font-size: .92rem; }
.hero-main { display: flex; gap: 14px; align-items: center; margin-top: 8px; }
.big-avatar { width: 78px; height: 78px; border-radius: 50%; background: linear-gradient(180deg,#dcfce7,#bbf7d0); background-size: cover; background-position: center; display: grid; place-items: center; color: #15803d; font-weight: 700; font-size: 1.6rem; }
.stats-row,.meta-row { display: flex; justify-content: space-between; gap: 12px; margin-top: 14px; color: #6b7280; }
.follow-btn { margin-top: 14px; border: none; background: #111827; color: #fff; border-radius: 999px; padding: 10px 16px; }
.follow-btn.active { background: #edf9f1; color: #1db954; }
.post-list { display: grid; gap: 14px; }
.post-content { margin: 0; line-height: 1.75; }
.post-image-grid { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 8px; margin-top: 12px; }
.post-image-grid img { width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 14px; }
</style>
