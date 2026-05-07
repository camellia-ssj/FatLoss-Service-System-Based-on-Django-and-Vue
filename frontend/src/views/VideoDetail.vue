<template>
  <AppShell>
    <div class="page-stack" v-if="course">
      <section class="glass-panel hero-card">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="video-shell">
          <video controls playsinline preload="metadata" class="video-player" @play="onVideoPlay" @error="onVideoError">
            <source :src="course.video_url" :type="videoMimeType">
            您的浏览器不支持视频播放
          </video>
          <div v-if="videoError" class="video-error">
            <p>视频无法播放</p>
            <small>请确认视频为 H.264 编码的 MP4 格式</small>
          </div>
        </div>
        <div class="hero-copy">
          <p class="muted">{{ course.level }} · {{ course.duration }} · {{ course.views_display }}次播放</p>
          <h2>{{ course.title }}</h2>
          <p class="muted">{{ course.instructor?.name || '平台课程' }}</p>
          <div class="action-row top-actions">
            <button class="icon-action heart" :class="{ active: course.liked }" @click="toggleLike"><span>{{ course.liked ? '♥' : '♡' }}</span><em>点赞</em><small>{{ course.likes }}</small></button>
            <button class="icon-action star" :class="{ active: course.collected }" @click="toggleCollect"><span>{{ course.collected ? '★' : '☆' }}</span><em>收藏</em></button>
          </div>
        </div>
      </section>

      <section class="glass-panel detail-card">
        <h3>课程介绍</h3>
        <p>{{ course.full_description || course.description }}</p>
      </section>

      <section class="glass-panel detail-card">
        <h3>课程评论</h3>
        <div class="comment-box">
          <textarea v-model="commentText" rows="3" placeholder="写下你的训练感受" />
          <button class="primary-btn" @click="submitComment">发表评论</button>
        </div>
        <div class="comment-list" v-if="course.comments?.length">
          <div class="comment-item" v-for="comment in course.comments" :key="comment.id">
            <div class="comment-head">
              <div class="comment-avatar" :style="avatarStyle(comment.avatar)">
                <span v-if="!comment.avatar">{{ comment.author_name?.slice(0, 1) || 'U' }}</span>
              </div>
              <div>
                <strong>{{ comment.author_name }}</strong>
                <p class="muted">{{ comment.time }}</p>
              </div>
            </div>
            <p>{{ comment.text }}</p>
          </div>
        </div>
        <div v-else class="empty-state">还没有评论</div>
      </section>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const route = useRoute()
const router = useRouter()
const course = ref(null)
const commentText = ref('')
const toast = ref('')
const hasRecordedPlay = ref(false)
const videoError = ref(false)
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }

const videoMimeType = computed(() => {
  const url = course.value?.video_url || ''
  if (url.endsWith('.webm')) return 'video/webm'
  if (url.endsWith('.ogg')) return 'video/ogg'
  return 'video/mp4'
})

const onVideoError = () => { videoError.value = true }

const fetchCourse = async () => {
  course.value = (await api.get(`/api/learn/courses/${route.params.id}/`)).data
}

const onVideoPlay = async () => {
  if (hasRecordedPlay.value) return
  hasRecordedPlay.value = true
  try {
    const { data } = await api.post(`/api/learn/courses/${route.params.id}/play/`)
    if (course.value) {
      course.value.views_display = data.views_display
    }
  } catch {}
}

const toggleLike = async () => {
  await api.post(`/api/learn/courses/${course.value.id}/like/`)
  await fetchCourse()
}

const toggleCollect = async () => {
  await api.post(`/api/learn/courses/${course.value.id}/collect/`)
  await fetchCourse()
}

const submitComment = async () => {
  if (!commentText.value.trim()) return flash('请输入评论内容')
  await api.post(`/api/learn/courses/${course.value.id}/comments/`, { text: commentText.value })
  commentText.value = ''
  flash('评论成功')
  await fetchCourse()
}

onMounted(fetchCourse)
</script>

<style scoped>
.hero-card,.detail-card { padding: 16px; background: #fff; }
.nav-back { border: none; background: transparent; display: inline-flex; align-items: center; gap: 4px; color: #2f3b4b; padding: 0; }
.nav-back span { font-size: 1.6rem; line-height: 1; }
.nav-back em { font-style: normal; font-size: .92rem; }
.video-shell { margin-top: 12px; border-radius: 24px; background: #111827; position: relative; }
.video-player { width: 100%; aspect-ratio: 16 / 10; object-fit: contain; display: block; border-radius: 24px; background: #000; }
.video-error { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #fff; background: rgba(0,0,0,.7); border-radius: 24px; }
.video-error p { font-size: 1.1rem; margin: 0 0 4px; }
.video-error small { color: #9ca3af; }
.hero-copy { margin-top: 14px; }
.hero-copy h2,.detail-card h3 { margin: 6px 0; }
.top-actions,.comment-head { display: flex; gap: 12px; align-items: center; }
.top-actions { margin-top: 14px; flex-wrap: wrap; }
.icon-action { border: 1px solid #e5e7eb; background: #fff; border-radius: 999px; padding: 10px 14px; display: inline-flex; align-items: center; gap: 6px; color: #5b6676; }
.icon-action em { font-style: normal; }
.icon-action small { color: var(--muted); }
.icon-action span { font-size: 1.1rem; font-weight: 400; }
.icon-action.heart.active { color: #ef476f; border-color: rgba(239,71,111,.24); background: rgba(239,71,111,.06); }
.icon-action.star.active { color: #f59e0b; border-color: rgba(245,158,11,.24); background: rgba(245,158,11,.08); }
.comment-box,.comment-list { display: grid; gap: 12px; margin-top: 14px; }
.comment-item { padding: 14px; border-radius: 16px; background: #f8fafc; border: 1px solid var(--line); }
.comment-avatar { width: 40px; height: 40px; border-radius: 14px; background: linear-gradient(180deg,#dcfce7,#bbf7d0); background-size: cover; background-position: center; display: grid; place-items: center; color: #15803d; font-weight: 700; }
</style>
