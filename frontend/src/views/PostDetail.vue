<template>
  <AppShell>
    <div class="page-stack" v-if="post">
      <section class="glass-panel post-card">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="post-head">
          <button class="author-box author-trigger" @click="goUser(post.user.id)">
            <div class="avatar" :style="avatarStyle(post.user.avatar)"><span v-if="!post.user.avatar">{{ post.user.username?.slice(0,1) || 'U' }}</span></div>
            <div><strong>{{ post.user.username }}</strong><p class="muted">{{ post.time }}</p></div>
          </button>
          <button v-if="post.user.id !== auth.user?.id" class="follow-btn" :class="{ active: post.following }" @click="toggleFollow">{{ post.following ? '已关注' : '关注' }}</button>
        </div>
        <p class="post-content">{{ post.content }}</p>
        <div class="post-image-grid" v-if="post.images?.length">
          <img v-for="(image, index) in post.images" :key="`${post.id}-${index}`" :src="image" :alt="post.content" @click="openPreview(index)" />
        </div>

        <!-- 图片预览 lightbox -->
        <Teleport to="body">
          <div v-if="previewVisible" class="lightbox" @click.self="closePreview">
            <button class="lb-close" @click="closePreview">✕</button>
            <button v-if="post.images.length > 1" class="lb-arrow lb-prev" @click="prevImage">‹</button>
            <img class="lb-img" :src="post.images[previewIndex]" :alt="post.content" />
            <button v-if="post.images.length > 1" class="lb-arrow lb-next" @click="nextImage">›</button>
            <span class="lb-counter">{{ previewIndex + 1 }} / {{ post.images.length }}</span>
          </div>
        </Teleport>
        <div class="tag-row" v-if="post.tags?.length"><span class="tag" v-for="tag in post.tags" :key="tag">#{{ tag }}</span></div>
        <div class="action-row">
          <button class="icon-action heart" :class="{ active: post.liked }" @click="toggleLike"><span>{{ post.liked ? '♥' : '♡' }}</span><em>点赞</em><small>{{ post.likes }}</small></button>
          <button class="icon-action star" :class="{ active: post.favorited }" @click="toggleFavorite"><span>{{ post.favorited ? '★' : '☆' }}</span><em>收藏</em><small>{{ post.favorites || 0 }}</small></button>
          <button class="icon-action" @click="sharePost"><span>↗</span><em>转发</em></button>
        </div>
      </section>

      <section class="comment-sheet glass-panel">
        <div class="comment-sheet-head">
          <div>
            <p>评论区</p>
            <strong>共 {{ comments.length }} 条评论</strong>
          </div>
          <button class="quick-comment-btn" @click="focusComposer">写评论</button>
        </div>
        <div class="comment-list" v-if="comments.length">
          <div class="comment-thread" v-for="comment in comments" :key="comment.id">
            <div class="comment-row">
              <button class="comment-avatar avatar-btn" @click="goUser(comment.author.id)" :style="avatarStyle(comment.author.avatar)"><span v-if="!comment.author.avatar">{{ comment.author.username?.slice(0,1) || 'U' }}</span></button>
              <div class="comment-main">
                <div class="comment-top">
                  <button class="name-btn" @click="goUser(comment.author.id)">{{ comment.author.username }}</button>
                  <button class="like-plain" :class="{ active: comment.liked }" @click="toggleCommentLike(comment)"><span>{{ comment.liked ? '♥' : '♡' }}</span><em>{{ comment.likes }}</em></button>
                </div>
                <p class="comment-text">{{ comment.text }}</p>
                <div class="comment-sub"><span>{{ formatDate(comment.created_at) }}</span><button class="sub-btn" @click="setReply(comment)">回复</button></div>
                <div class="reply-stack" v-if="comment.replies?.length">
                  <div class="reply-row" v-for="reply in comment.replies" :key="reply.id">
                    <button class="mini-dot-avatar avatar-btn" @click="goUser(reply.author.id)" :style="avatarStyle(reply.author.avatar)"><span v-if="!reply.author.avatar">{{ reply.author.username?.slice(0,1) || 'U' }}</span></button>
                    <div class="comment-main reply-main">
                      <div class="comment-top">
                        <button class="name-btn" @click="goUser(reply.author.id)">{{ reply.author.username }}</button>
                        <button class="like-plain" :class="{ active: reply.liked }" @click="toggleCommentLike(reply)"><span>{{ reply.liked ? '♥' : '♡' }}</span><em>{{ reply.likes || 0 }}</em></button>
                      </div>
                      <p class="comment-text">{{ reply.text }}</p>
                      <div class="comment-sub"><span>{{ formatDate(reply.created_at) }}</span><button class="sub-btn" @click="setReply(comment, reply)">回复</button></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">还没有评论</div>

        <div class="emoji-panel" v-if="showEmojiPicker">
          <button v-for="emoji in emojiOptions" :key="emoji" class="emoji-choice" @click="appendEmoji(emoji)">{{ emoji }}</button>
        </div>

        <div class="composer-bar">
          <textarea ref="composerRef" v-model="commentText" rows="1" :placeholder="replyPlaceholder" />
          <button class="emoji-btn" @click="showEmojiPicker = !showEmojiPicker">☺</button>
          <button v-if="replyTarget" class="sub-btn cancel-btn" @click="clearReply">取消</button>
          <button class="send-btn" @click="submitComment">发送</button>
        </div>
      </section>
      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const post = ref(null)
const comments = ref([])
const commentText = ref('')
const composerRef = ref(null)
const replyTarget = ref(null)
const toast = ref('')
const showEmojiPicker = ref(false)
const previewVisible = ref(false)
const previewIndex = ref(0)
const emojiOptions = ['😀','😁','🥰','😍','😎','🤩','🥹','😂','😭','😤','🔥','💪','👏','✨','❤️','🎉']
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}
const openPreview = (index) => { previewIndex.value = index; previewVisible.value = true }
const closePreview = () => { previewVisible.value = false }
const prevImage = () => { previewIndex.value = (previewIndex.value - 1 + post.value.images.length) % post.value.images.length }
const nextImage = () => { previewIndex.value = (previewIndex.value + 1) % post.value.images.length }
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }
const formatDate = (v) => new Date(v).toLocaleString('zh-CN', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })
const replyPlaceholder = computed(() => replyTarget.value ? `回复 ${replyTarget.value.replyUser?.username || replyTarget.value.author.username}` : '有什么想法，展开说说')
const fetchPost = async () => { post.value = (await api.get(`/api/community/posts/${route.params.id}/`)).data }
const fetchComments = async () => { comments.value = (await api.get(`/api/community/posts/${route.params.id}/comments/`)).data }
const toggleLike = async () => { await api.post(`/api/community/posts/${post.value.id}/like/`); await fetchPost() }
const toggleFavorite = async () => { await api.post(`/api/community/posts/${post.value.id}/favorite/`); await fetchPost() }
const toggleFollow = async () => { await api.post(`/api/community/follow/${post.value.user.id}/`); await fetchPost() }
const toggleCommentLike = async (comment) => { await api.post(`/api/community/comments/${comment.id}/like/`); await fetchComments() }
const setReply = (rootComment, reply = null) => { replyTarget.value = { rootComment, replyUser: reply?.author || null, author: rootComment.author }; focusComposer() }
const clearReply = () => { replyTarget.value = null }
const focusComposer = () => {
  composerRef.value?.focus()
  composerRef.value?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}
const goUser = (id) => router.push(`/community/user/${id}`)
const appendEmoji = (emoji) => { commentText.value = `${commentText.value}${emoji}`; showEmojiPicker.value = false }
const submitComment = async () => {
  if (!commentText.value.trim()) return flash('请输入评论内容')
  const text = replyTarget.value?.replyUser ? `回复 ${replyTarget.value.replyUser.username}：${commentText.value}` : commentText.value
  await api.post(`/api/community/posts/${post.value.id}/comments/`, { text, parent_id: replyTarget.value?.rootComment.id || null })
  commentText.value = ''
  replyTarget.value = null
  showEmojiPicker.value = false
  flash('评论成功')
  await Promise.all([fetchPost(), fetchComments()])
}
const sharePost = async () => {
  const link = window.location.href
  try {
    if (navigator.share) await navigator.share({ title: '减脂动态', text: post.value.content, url: link })
    else if (navigator.clipboard) { await navigator.clipboard.writeText(link); flash('链接已复制') }
  } catch { flash('已取消转发') }
}
onMounted(async () => { await auth.fetchUser(); await Promise.all([fetchPost(), fetchComments()]) })
</script>

<style scoped>
.nav-back{border:none;background:transparent;display:inline-flex;align-items:center;gap:4px;color:#2f3b4b;padding:0}.nav-back span{font-size:1.6rem;line-height:1}.nav-back em{font-style:normal;font-size:.92rem}.post-card,.comment-sheet{padding:16px;background:#fff}.post-head,.author-box,.action-row{display:flex;justify-content:space-between;align-items:center;gap:12px}.author-trigger,.avatar-btn,.name-btn,.like-plain,.sub-btn,.send-btn,.emoji-btn,.emoji-choice{border:none;background:transparent;padding:0}.author-box{justify-content:flex-start}.avatar,.comment-avatar,.mini-dot-avatar{background:linear-gradient(180deg,#dcfce7,#bbf7d0);background-size:cover;background-position:center;display:grid;place-items:center;color:#15803d;font-weight:700}.avatar{width:46px;height:46px;border-radius:16px;flex:0 0 46px}.follow-btn{border:none;background:#f3f6fa;color:#556070;border-radius:999px;padding:9px 14px}.follow-btn.active{background:#edf9f1;color:#1db954}.post-content{margin:16px 0 0;line-height:1.78}.post-image-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:14px}.post-image-grid img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:16px;cursor:pointer;transition:opacity .15s}.post-image-grid img:active{opacity:.7}.tag-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.tag{padding:6px 10px;border-radius:999px;background:#eef8f1;color:var(--mint)}.action-row{margin-top:16px;flex-wrap:wrap}.icon-action{border:1px solid #e5e7eb;background:#fff;border-radius:999px;padding:10px 14px;display:inline-flex;align-items:center;gap:6px;color:#5b6676}.icon-action em{font-style:normal}.icon-action small{color:var(--muted)}.icon-action span{font-size:1.1rem;font-weight:400}.icon-action.active.heart{color:#ef476f;border-color:rgba(239,71,111,.24);background:rgba(239,71,111,.06)}.icon-action.active.star{color:#f59e0b;border-color:rgba(245,158,11,.24);background:rgba(245,158,11,.08)}.comment-sheet{border-radius:28px 28px 0 0}.comment-sheet-head{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:4px 0 18px}.comment-sheet-head p{margin:0;color:#9aa3af;font-size:.82rem;letter-spacing:.12em}.comment-sheet-head strong{display:block;margin-top:6px;color:#111827;font-size:1.15rem}.quick-comment-btn{border:none;border-radius:999px;padding:10px 14px;background:#edf9f1;color:#119243;font-weight:600;white-space:nowrap}.comment-list{display:grid;gap:18px}.comment-row,.reply-row{display:grid;grid-template-columns:40px 1fr;gap:12px;align-items:start}.comment-avatar{width:40px;height:40px;border-radius:999px}.mini-dot-avatar{width:26px;height:26px;border-radius:999px;font-size:.7rem}.comment-top,.comment-sub{display:flex;justify-content:space-between;align-items:center;gap:12px}.comment-main{min-width:0}.name-btn{color:#818896;font-weight:600}.comment-text{margin:6px 0;color:#111827;line-height:1.65}.comment-sub{color:#a1a8b3;font-size:.86rem;justify-content:flex-start;gap:16px}.sub-btn{color:#8f96a3;font-size:.86rem}.like-plain{color:#8d95a3;display:inline-flex;align-items:center;gap:3px;font-size:.98rem}.like-plain em{font-style:normal;font-size:.9rem}.like-plain.active{color:#ef476f}.reply-stack{margin-top:10px;display:grid;gap:10px}.reply-main{padding:0;background:transparent}.emoji-panel{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:8px;margin-top:14px;padding:12px;border-radius:18px;background:#f8fafc}.emoji-choice{height:36px;border-radius:12px;background:#fff;font-size:1.2rem}.composer-bar{position:sticky;bottom:0;display:grid;grid-template-columns:1fr auto auto auto;gap:10px;align-items:center;background:#fff;padding-top:14px;margin-top:16px}.composer-bar textarea{min-height:44px;max-height:100px;border-radius:999px;padding:12px 16px;background:#f5f7fb}.emoji-btn{width:38px;height:38px;border-radius:999px;background:#f5f7fb;color:#6b7280;font-size:1.1rem}.cancel-btn{color:#9ca3af;padding:0 6px}.send-btn{padding:10px 14px;border-radius:999px;background:#111827;color:#fff}
.lightbox{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;animation:lb-in .2s ease}.lb-img{max-width:92vw;max-height:82vh;object-fit:contain;border-radius:8px;user-select:none}.lb-close{position:absolute;top:16px;right:16px;width:40px;height:40px;border:none;border-radius:999px;background:rgba(255,255,255,.15);color:#fff;font-size:1.2rem;cursor:pointer;z-index:1}.lb-arrow{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:44px;border:none;border-radius:999px;background:rgba(255,255,255,.12);color:#fff;font-size:1.8rem;cursor:pointer;display:grid;place-items:center}.lb-prev{left:12px}.lb-next{right:12px}.lb-counter{position:absolute;bottom:24px;left:50%;transform:translateX(-50%);color:rgba(255,255,255,.7);font-size:.88rem;background:rgba(0,0,0,.4);padding:6px 14px;border-radius:999px}@keyframes lb-in{from{opacity:0}to{opacity:1}}
</style>
