<template>
  <AppShell>
    <div class="page-stack">
      <section v-if="article" class="glass-panel article-detail">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>

        <div v-if="article.image" class="article-cover">
          <img :src="article.image" :alt="article.title" />
        </div>

        <div class="article-head">
          <div v-if="!article.image" class="article-icon">{{ article.icon }}</div>
          <div>
            <div class="article-meta">
              <span v-if="article.tag">{{ article.tag }}</span>
              <span>{{ article.read_time }}</span>
            </div>
            <h2>{{ article.title }}</h2>
            <p class="muted">{{ article.excerpt }}</p>
            <div class="action-row top-actions">
              <button class="icon-action heart" :class="{ active: article.liked }" @click="toggleLike">
                <span>{{ article.liked ? '♥' : '♡' }}</span><em>点赞</em><small>{{ article.likes }}</small>
              </button>
              <button class="icon-action star" :class="{ active: article.collected }" @click="toggleCollect">
                <span>{{ article.collected ? '★' : '☆' }}</span><em>收藏</em>
              </button>
            </div>
          </div>
        </div>

        <article class="article-content">
          <p v-for="(paragraph, index) in paragraphs" :key="index">{{ paragraph }}</p>
        </article>
      </section>

      <section v-if="article" class="glass-panel comment-card">
        <h3>知识评论</h3>
        <div class="comment-box">
          <textarea v-model="commentText" rows="3" placeholder="写下你的阅读想法" />
          <button class="primary-btn" @click="submitComment">发表评论</button>
        </div>
        <div class="comment-list" v-if="article.comments?.length">
          <div class="comment-item" v-for="comment in article.comments" :key="comment.id">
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

      <section v-else class="glass-panel article-detail">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="empty-state">知识内容加载中...</div>
      </section>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const route = useRoute()
const router = useRouter()
const article = ref(null)
const commentText = ref('')
const toast = ref('')
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const paragraphs = computed(() => {
  const content = article.value?.content || article.value?.excerpt || ''
  return content
    .split(/\n+/)
    .map((item) => item.trim())
    .filter(Boolean)
})

const fetchArticle = async () => {
  try {
    const { data } = await api.get(`/api/learn/articles/${route.params.id}/`)
    article.value = data
  } catch {
    flash('知识内容加载失败，请稍后重试')
  }
}

const toggleLike = async () => {
  await api.post(`/api/learn/articles/${article.value.id}/like/`)
  await fetchArticle()
}

const toggleCollect = async () => {
  await api.post(`/api/learn/articles/${article.value.id}/collect/`)
  await fetchArticle()
}

const submitComment = async () => {
  if (!commentText.value.trim()) return flash('请输入评论内容')
  await api.post(`/api/learn/articles/${article.value.id}/comments/`, { text: commentText.value })
  commentText.value = ''
  flash('评论成功')
  await fetchArticle()
}

onMounted(fetchArticle)
</script>

<style scoped>
.article-detail,
.comment-card {
  padding: 18px;
  background: #fff;
}

.nav-back {
  border: none;
  background: transparent;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #2f3b4b;
  padding: 0;
  cursor: pointer;
}

.nav-back span {
  font-size: 1.6rem;
  line-height: 1;
}

.nav-back em {
  font-style: normal;
  font-size: .92rem;
}

.article-cover {
  margin-top: 14px;
  overflow: hidden;
  border-radius: 22px;
  background: #f8fafc;
}

.article-cover img {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  display: block;
}

.article-head {
  display: grid;
  grid-template-columns: 52px 1fr;
  gap: 14px;
  align-items: flex-start;
  margin-top: 18px;
}

.article-icon {
  width: 52px;
  height: 52px;
  display: grid;
  place-items: center;
  border-radius: 18px;
  background: #f0fdf4;
  font-size: 1.7rem;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  color: var(--muted);
  font-size: .82rem;
}

.article-meta span {
  padding: 5px 9px;
  border-radius: 999px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.article-head h2 {
  margin: 12px 0 8px;
  font-size: 1.35rem;
  line-height: 1.35;
}

.article-cover + .article-head {
  grid-template-columns: 1fr;
}

.top-actions,
.comment-head {
  display: flex;
  gap: 12px;
  align-items: center;
}

.top-actions {
  margin-top: 14px;
  flex-wrap: wrap;
}

.icon-action {
  border: 1px solid #e5e7eb;
  background: #fff;
  border-radius: 999px;
  padding: 10px 14px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #5b6676;
  cursor: pointer;
}

.icon-action em {
  font-style: normal;
}

.icon-action small {
  color: var(--muted);
}

.icon-action span {
  font-size: 1.1rem;
  font-weight: 400;
}

.icon-action.heart.active {
  color: #ef476f;
  border-color: rgba(239, 71, 111, .24);
  background: rgba(239, 71, 111, .06);
}

.icon-action.star.active {
  color: #f59e0b;
  border-color: rgba(245, 158, 11, .24);
  background: rgba(245, 158, 11, .08);
}

.article-content {
  margin-top: 18px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
  color: #334155;
  line-height: 1.9;
  font-size: .98rem;
}

.article-content p {
  margin: 0 0 14px;
}

.comment-card h3 {
  margin: 0;
}

.comment-box,
.comment-list {
  display: grid;
  gap: 12px;
  margin-top: 14px;
}

.comment-item {
  padding: 14px;
  border-radius: 16px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.comment-avatar {
  width: 40px;
  height: 40px;
  border-radius: 14px;
  background: linear-gradient(180deg, #dcfce7, #bbf7d0);
  background-size: cover;
  background-position: center;
  display: grid;
  place-items: center;
  color: #15803d;
  font-weight: 700;
}

@media (max-width: 720px) {
  .article-detail,
  .comment-card {
    padding: 16px;
  }

  .article-head {
    grid-template-columns: 1fr;
  }
}
</style>
