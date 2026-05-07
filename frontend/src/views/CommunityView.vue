<template>
  <AppShell>
    <div class="page-stack">
      <section class="community-head glass-panel compact-panel">
        <div>
          <h2>动态</h2>
          <p class="muted">看看大家今天的训练和饮食状态</p>
        </div>
        <button class="publish-fab" @click="router.push('/community/publish')">＋</button>
      </section>

      <section class="glass-panel compact-panel">
        <div class="chip-row">
          <button class="chip" :class="{ active: filter === 'latest' }" @click="setFilter('latest')">最新</button>
          <button class="chip" :class="{ active: filter === 'hot' }" @click="setFilter('hot')">热门</button>
          <button class="chip" :class="{ active: filter === 'following' }" @click="setFilter('following')">关注</button>
        </div>
      </section>

      <section v-if="posts.length" class="post-list">
        <article class="post-card glass-panel compact-panel" v-for="post in posts" :key="post.id">
          <div class="post-head">
            <div class="author-box" @click="goDetail(post.id)">
              <div class="avatar" :style="avatarStyle(post.user.avatar)">
                <span v-if="!post.user.avatar">{{ post.user.username?.slice(0, 1) || 'U' }}</span>
              </div>
              <div>
                <strong>{{ post.user.username }}</strong>
                <p class="muted">{{ post.time }}</p>
              </div>
            </div>
            <button v-if="post.user.id !== auth.user?.id" class="follow-btn" :class="{ active: post.following }" @click="toggleFollow(post)">
              {{ post.following ? '已关注' : '关注' }}
            </button>
          </div>

          <div class="post-main" @click="goDetail(post.id)">
            <p class="post-content clamp-3">{{ post.content }}</p>
            <div class="post-image-grid" v-if="post.images?.length">
              <div class="grid-item" v-for="(image, index) in visibleImages(post.images)" :key="`${post.id}-${index}`">
                <img :src="image" :alt="post.content" />
                <div v-if="index === 3 && post.images.length > 4" class="more-mask">+{{ post.images.length - 3 }}</div>
              </div>
            </div>
            <div class="tag-row" v-if="post.tags?.length">
              <span class="tag" v-for="tag in post.tags" :key="tag">#{{ tag }}</span>
            </div>
          </div>

          <div class="action-row">
            <button class="flat-action heart" :class="{ active: post.liked }" @click="toggleLike(post)"><span>{{ post.liked ? '♥' : '♡' }}</span><em>点赞</em><small>{{ post.likes }}</small></button>
            <button class="flat-action star" :class="{ active: post.favorited }" @click="toggleFavorite(post)"><span>{{ post.favorited ? '★' : '☆' }}</span><em>收藏</em><small>{{ post.favorites || 0 }}</small></button>
            <button class="flat-action" @click="goDetail(post.id)"><span>💬</span><em>评论</em><small>{{ post.comments }}</small></button>
            <button class="flat-action" @click="sharePost(post)"><span>↗</span><em>转发</em></button>
          </div>
        </article>
      </section>
      <div v-else class="empty-state">暂无动态，去右上角发布第一条吧。</div>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const auth = useAuthStore()
const posts = ref([])
const filter = ref('latest')
const toast = ref('')
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}
const visibleImages = (images) => images.slice(0, 4)
const fetchPosts = async () => {
  try { posts.value = (await api.get(`/api/community/posts/?filter=${filter.value}`)).data }
  catch (error) { posts.value = []; flash(error.response?.data?.message || '动态加载失败') }
}
const setFilter = async (type) => { filter.value = type; await fetchPosts() }
const goDetail = (id) => router.push(`/community/post/${id}`)
const toggleLike = async (post) => { await api.post(`/api/community/posts/${post.id}/like/`); await fetchPosts() }
const toggleFavorite = async (post) => { await api.post(`/api/community/posts/${post.id}/favorite/`); flash(post.favorited ? '已取消收藏' : '已收藏'); await fetchPosts() }
const toggleFollow = async (post) => { await api.post(`/api/community/follow/${post.user.id}/`); await fetchPosts() }
const sharePost = async (post) => {
  const link = `${window.location.origin}/community/post/${post.id}`
  try {
    if (navigator.share) await navigator.share({ title: '减脂动态', text: post.content, url: link })
    else if (navigator.clipboard) { await navigator.clipboard.writeText(link); flash('链接已复制') }
  } catch { flash('已取消转发') }
}
onMounted(async () => { await auth.fetchUser(); await fetchPosts() })
</script>

<style scoped>
.compact-panel{padding:16px;background:#fff}.community-head,.post-head,.author-box,.action-row{display:flex;justify-content:space-between;align-items:center;gap:12px}.community-head h2{margin:0 0 4px}.publish-fab{width:42px;height:42px;border:none;border-radius:14px;background:linear-gradient(180deg,#2fd46f 0%,#1db954 100%);color:#fff;font-size:1.4rem;box-shadow:0 10px 18px rgba(34,197,94,.22)}
.post-list{display:grid;gap:14px}.post-card{padding:16px;background:#fff}.author-box,.post-main{cursor:pointer}.avatar{width:46px;height:46px;border-radius:16px;background:linear-gradient(180deg,#dcfce7,#bbf7d0);background-size:cover;background-position:center;display:grid;place-items:center;color:#15803d;font-weight:700;flex:0 0 46px}.follow-btn{border:none;background:#f3f6fa;color:#556070;border-radius:999px;padding:9px 14px}.follow-btn.active{background:#edf9f1;color:#1db954}
.post-content{margin:14px 0 0;line-height:1.78}.clamp-3{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.post-image-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:14px}.grid-item{position:relative}.post-image-grid img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:16px}.more-mask{position:absolute;inset:0;border-radius:16px;background:rgba(12,18,28,.42);color:#fff;display:grid;place-items:center;font-size:1.4rem;font-weight:700}
.tag-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.tag{padding:6px 10px;border-radius:999px;background:#eef8f1;color:var(--mint)}.action-row{margin-top:16px;justify-content:space-between}.flat-action{border:none;background:transparent;padding:0;display:inline-flex;align-items:center;gap:6px;color:#5b6676}.flat-action span{font-size:1rem}.flat-action em{font-style:normal}.flat-action small{color:var(--muted)}.flat-action.heart.active{color:#ef476f}.flat-action.star.active{color:#f59e0b}
@media (max-width:720px){.post-image-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.action-row{flex-wrap:nowrap;overflow:auto;gap:16px}}
</style>
