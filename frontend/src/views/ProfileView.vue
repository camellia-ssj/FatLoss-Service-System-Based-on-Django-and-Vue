<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel hero">
        <div class="overlay"></div>
        <div class="hero-cover">
          <div class="hero-cover-row">
            <div class="avatar-stack">
              <div class="avatar big" :style="avatarStyle(auth.user?.avatar)"><span v-if="!auth.user?.avatar">{{ auth.user?.username?.slice(0,1)||'U' }}</span></div>
            </div>
            <div class="hero-identity">
              <h2>{{ auth.user?.username }}</h2>
            </div>
          </div>
        </div>
        <div class="hero-body">
          <div class="hero-card">
            <div class="hero-card-top">
              <div class="stats-bar compact-stats">
                <button class="stat" @click="router.push('/shop/orders')"><strong>{{ orderCount }}</strong><span>订单</span></button>
                <button class="stat" @click="router.push('/me/mutuals')"><strong>{{ stats.mutual_count ?? 0 }}</strong><span>互关</span></button>
                <button class="stat" @click="router.push('/me/following')"><strong>{{ stats.following_count ?? 0 }}</strong><span>关注</span></button>
                <button class="stat" @click="router.push('/me/followers')"><strong>{{ stats.follower_count ?? 0 }}</strong><span>粉丝</span></button>
              </div>
              <button class="edit-btn" @click="router.push('/me/edit')">编辑主页</button>
            </div>
            <p class="bio compact-bio">{{ auth.user?.bio || '知不可乎骤得，托遗响于悲风。' }}</p>
          </div>
        </div>
      </section>

      <section class="glass-panel quick-entry-card">
        <button class="entry-card" @click="router.push('/me/records')">
          <div class="entry-visual"><span class="metric-chip">BMI</span><div class="trend-line" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div></div>
          <div class="entry-copy"><span class="entry-eyebrow">身体指标档案</span><strong>数据追踪</strong><p class="muted">记录身高、体重、三围，BMI 自动计算</p></div>
          <span class="entry-arrow">→</span>
        </button>
      </section>

      <section class="glass-panel social-box">
        <div class="title-row"><div><h3>我的互动</h3></div></div>
        <div class="tabs">
          <button v-for="item in tabs" :key="item.key" class="tab" :class="{active:active===item.key}" @click="active=item.key">{{ item.label }}</button>
        </div>

        <div v-if="active==='likedPosts'" class="panel">
          <div class="sub"><p class="muted">只显示最近点赞的动态</p><button class="link-btn" @click="router.push('/me/likes')">查看全部</button></div>
          <div v-if="likedPostsPreview.length" class="post-grid"><button class="post-card" v-for="item in likedPostsPreview" :key="item.id" @click="goPost(item.id)"><strong>{{ item.user.username }}</strong><p>{{ item.content }}</p><div class="pics" v-if="item.images?.length"><div class="pic" v-for="(image,index) in visibleImages(item.images)" :key="`${item.id}-${index}`"><img :src="image" :alt="item.content"><div v-if="index===3&&item.images.length>4" class="mask">+{{ item.images.length-3 }}</div></div></div></button></div>
          <div v-else class="empty-inline">还没有点赞动态</div>
        </div>

        <div v-else-if="active==='favoritedPosts'" class="panel">
          <div class="sub"><p class="muted">只显示最近收藏的动态</p><button class="link-btn" @click="router.push('/me/favorites/posts')">查看全部</button></div>
          <div v-if="favoritedPostsPreview.length" class="post-grid"><button class="post-card" v-for="item in favoritedPostsPreview" :key="item.id" @click="goPost(item.id)"><strong>{{ item.user.username }}</strong><p>{{ item.content }}</p><div class="pics" v-if="item.images?.length"><div class="pic" v-for="(image,index) in visibleImages(item.images)" :key="`${item.id}-${index}`"><img :src="image" :alt="item.content"><div v-if="index===3&&item.images.length>4" class="mask">+{{ item.images.length-3 }}</div></div></div></button></div>
          <div v-else class="empty-inline">还没有收藏动态</div>
        </div>

        <div v-else-if="active==='likedCourses'" class="panel">
          <div class="sub"><p class="muted">只显示最近点赞的课程</p><button class="link-btn" @click="router.push('/me/likes/courses')">查看全部</button></div>
          <div v-if="likedCoursesPreview.length" class="course-grid"><button class="course-card" v-for="item in likedCoursesPreview" :key="item.id" @click="goCourse(item.id)"><img :src="item.thumbnail" :alt="item.title"><div><strong>{{ item.title }}</strong><p class="muted">{{ item.duration }} · {{ item.level }}</p></div></button></div>
          <div v-else class="empty-inline">还没有点赞课程</div>
        </div>

        <div v-else class="panel">
          <div class="sub"><p class="muted">只显示最近收藏的课程</p><button class="link-btn" @click="router.push('/me/favorites/courses')">查看全部</button></div>
          <div v-if="collectedCoursesPreview.length" class="course-grid"><button class="course-card" v-for="item in collectedCoursesPreview" :key="item.id" @click="goCourse(item.id)"><img :src="item.thumbnail" :alt="item.title"><div><strong>{{ item.title }}</strong><p class="muted">{{ item.duration }} · {{ item.level }}</p></div></button></div>
          <div v-else class="empty-inline">还没有收藏课程</div>
        </div>
      </section>

      <section class="stats-grid">
        <div class="glass-panel mini-stat" v-for="item in statList" :key="item.label"><strong>{{ item.value }}</strong><span class="muted">{{ item.label }}</span></div>
      </section>

      <section class="glass-panel settings-card"><button class="logout-btn" @click="logout">退出登录</button></section>
      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { computed,onMounted,ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'
const router=useRouter(),auth=useAuthStore(),toast=ref(''),stats=ref({}),orders=ref([]),likedPosts=ref([]),favoritedPosts=ref([]),likedCourses=ref([]),collectedCourses=ref([]),active=ref('likedPosts')
const tabs=[{ key:'likedPosts',label:'点赞动态'},{ key:'favoritedPosts',label:'收藏动态'},{ key:'likedCourses',label:'点赞课程'},{ key:'collectedCourses',label:'收藏课程'}]
const statList=computed(()=>([{ label:'累计打卡',value:stats.value.check_in_count??0},{ label:'连续天数',value:stats.value.current_streak??0},{ label:'发帖数',value:stats.value.posts_published??0},{ label:'减重 kg',value:stats.value.weight_loss??0 }]))
const orderCount=computed(()=>orders.value.length)
const likedPostsPreview=computed(()=>likedPosts.value.slice(0,3)),favoritedPostsPreview=computed(()=>favoritedPosts.value.slice(0,3)),likedCoursesPreview=computed(()=>likedCourses.value.slice(0,2)),collectedCoursesPreview=computed(()=>collectedCourses.value.slice(0,2))
const visibleImages=(images)=>images.slice(0,4),avatarStyle=(url)=>url?({ backgroundImage:`url(${url})` }):{}
const flash=(msg)=>{toast.value=msg;setTimeout(()=>{toast.value=''},2200)}
const fetchStats=async()=>{stats.value=(await api.get('/api/auth/stats/')).data}
const fetchOrders=async()=>{orders.value=(await api.get('/api/shop/orders/')).data}
const fetchLikedPosts=async()=>{likedPosts.value=(await api.get('/api/community/posts/liked/')).data}
const fetchFavoritedPosts=async()=>{favoritedPosts.value=(await api.get('/api/community/posts/favorited/')).data}
const fetchLikedCourses=async()=>{likedCourses.value=(await api.get('/api/learn/courses/my-liked/')).data}
const fetchCollectedCourses=async()=>{collectedCourses.value=(await api.get('/api/learn/courses/my-collections/')).data}
const goPost=(id)=>router.push(`/community/post/${id}`),goCourse=(id)=>router.push(`/learn/course/${id}`),logout=()=>{auth.logout();router.push('/auth')}
onMounted(async()=>{await auth.fetchUser();await Promise.all([fetchStats(),fetchOrders(),fetchLikedPosts(),fetchFavoritedPosts(),fetchLikedCourses(),fetchCollectedCourses()])})
</script>

<style scoped>
.page-stack,.page-stack>*{min-width:0}.hero,.social-box,.mini-stat,.edit-box,.settings-card,.quick-entry-card{width:100%;max-width:100%;margin:0 auto;padding:16px;background:#fff;overflow:hidden}.hero{position:relative;padding:0;background:radial-gradient(circle at 14% 16%,rgba(255,255,255,.22),transparent 20%),radial-gradient(circle at 84% 14%,rgba(246,255,250,.28),transparent 22%),radial-gradient(circle at 68% 72%,rgba(209,249,227,.22),transparent 28%),linear-gradient(135deg,#71d3a8 0%,#8ee0b8 36%,#b3f0cf 68%,#dffbef 100%);border:1px solid rgba(142,211,179,.22)}.hero-cover{padding:14px 14px 52px;background:transparent}.hero-cover-row{display:flex;align-items:center;gap:12px;min-height:92px}.overlay{position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,0) 34%),radial-gradient(circle at 22% 18%,rgba(255,255,255,.14),transparent 18%),radial-gradient(circle at 76% 16%,rgba(239,255,247,.14),transparent 18%);pointer-events:none}.hero-body{position:relative;z-index:1;padding:0 14px 14px;margin-top:-38px}.stats-bar,.title-row,.edit-row,.sub,.hero-card-top{display:flex;align-items:center;gap:12px;position:relative;z-index:1}.title-row,.sub,.hero-card-top{justify-content:space-between}.hero-identity{display:grid;gap:4px;min-width:0}.hero-identity h2{margin:0;color:#ffffff;font-size:1.84rem;line-height:1.06;text-shadow:0 2px 10px rgba(32,84,60,.18)}.hero-card{display:grid;gap:12px;background:rgba(255,255,255,.97);border:1px solid rgba(232,243,236,.95);border-radius:22px;padding:14px 14px 12px;box-shadow:0 14px 30px rgba(85,140,112,.08)}.avatar-stack{position:relative;flex:0 0 auto}.avatar{background:linear-gradient(180deg,#dcfce7,#bbf7d0);background-size:cover;background-position:center;display:grid;place-items:center;color:#15803d;font-weight:700;border-radius:50%}.big{width:74px;height:74px;border:3px solid rgba(255,255,255,.96);box-shadow:0 10px 22px rgba(74,137,108,.18);flex:0 0 74px}.mid{width:64px;height:64px}.edit-btn{border:none;background:#f5fbf7;border-radius:12px;padding:10px 16px;font-weight:700;color:#265c45;border:1px solid rgba(187,223,203,.65);width:auto;flex:0 0 auto}.stats-bar{margin-top:0;background:transparent;backdrop-filter:none;-webkit-backdrop-filter:none;border:none;border-radius:0;padding:0;box-shadow:none;flex:1;min-width:0}.compact-stats{gap:0;justify-content:flex-start}.stat{flex:1;min-width:0;border:none;background:transparent;display:grid;place-items:center;gap:2px;padding:0}.stat strong{font-size:1.48rem;color:#20242d;line-height:1}.stat span{font-size:.82rem;color:#6f7d75}.compact-bio{margin:0;color:#3f4a44;line-height:1.62;font-size:.95rem}.tabs{display:flex;gap:10px;overflow-x:auto;overflow-y:hidden;padding:8px 0 12px;margin-top:10px;border-bottom:1px solid #eef4f0;scrollbar-width:none}.tabs::-webkit-scrollbar{display:none}.tab{border:none;background:transparent;padding:8px 0;flex:1 1 0;white-space:nowrap;color:#7b877f;font-weight:600;position:relative}.tab.active{color:#173d2b}.tab.active::after{content:'';position:absolute;left:18%;right:18%;bottom:-13px;height:3px;border-radius:999px;background:#28a168}.panel{padding-top:16px}.sub{min-height:32px;padding:2px 0 10px}.sub p{margin:0;flex:1;line-height:1.5}.link-btn{border:none;background:transparent;padding:0;color:#5a7b68;font-size:.8rem}.stats-grid,.form-grid,.post-grid,.course-grid{display:grid;gap:12px;min-width:0}.form-grid,.post-grid,.course-grid{width:100%}.stats-grid{width:100%;grid-template-columns:repeat(4,minmax(0,1fr));justify-items:stretch}.stats-grid>.mini-stat{width:100%}.mini-stat{text-align:center}.mini-stat strong{display:block;margin-bottom:4px;font-size:1.35rem}.post-card,.course-card{border:1px solid var(--line);background:#f8fafc;border-radius:18px;text-align:left;max-width:100%}.post-card{width:100%;padding:14px}.post-card p{margin:8px 0 0;line-height:1.6;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.pics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:12px}.pic{position:relative}.pics img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:16px}.mask{position:absolute;inset:0;border-radius:16px;background:rgba(12,18,28,.42);color:#fff;display:grid;place-items:center;font-size:1rem;font-weight:700}.course-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.course-card{width:100%;padding:14px;display:grid;grid-template-columns:88px minmax(0,1fr);gap:12px;align-items:center}.course-card img{width:88px;height:66px;border-radius:14px;object-fit:cover}.quick-entry-card{padding:0;background:transparent;border:none;box-shadow:none}.entry-card{width:100%;max-width:100%;border:none;border-radius:24px;background:linear-gradient(135deg,#eefcf4 0%,#e9fff3 55%,#dff4ff 100%);padding:18px 18px 18px 20px;text-align:left;display:flex;justify-content:space-between;align-items:center;gap:16px}.entry-visual{width:92px;min-height:84px;border-radius:20px;background:rgba(255,255,255,.76);border:1px solid rgba(121,193,157,.2);padding:12px;display:grid;align-content:space-between;box-shadow:inset 0 1px 0 rgba(255,255,255,.8)}.metric-chip{display:inline-flex;width:fit-content;padding:4px 10px;border-radius:999px;background:#ebfff3;color:#14914c;font-size:.75rem;font-weight:700}.trend-line{display:flex;align-items:end;gap:6px;min-height:34px}.trend-line span{width:8px;border-radius:999px;background:linear-gradient(180deg,#61d68d 0%,#3bb7ff 100%)}.trend-line span:nth-child(1){height:12px}.trend-line span:nth-child(2){height:18px}.trend-line span:nth-child(3){height:26px}.trend-line span:nth-child(4){height:22px}.trend-line span:nth-child(5){height:30px}.entry-copy{display:grid;gap:4px;flex:1}.entry-eyebrow{font-size:.74rem;letter-spacing:.12em;color:#6fb58b}.entry-card strong{font-size:1.18rem}.entry-card p{margin:0}.entry-arrow{width:34px;height:34px;border-radius:999px;background:rgba(29,185,84,.12);color:#14914c;display:grid;place-items:center}.settings-card{display:flex;justify-content:center;padding:18px;background:transparent;box-shadow:none;border:none}.logout-btn{border:none;border-radius:18px;padding:14px 28px;min-width:200px;background:linear-gradient(180deg,#ff7c7c 0%,#ef4444 100%);color:#fff;font-weight:700;box-shadow:0 10px 24px rgba(239,68,68,.24)}.empty-inline{color:#6b7280;padding:14px 0}@media (max-width:720px){.hero-cover{padding:12px 12px 50px}.hero-cover-row{min-height:84px}.hero-identity h2{font-size:1.66rem}.hero-body{padding:0 12px 12px;margin-top:-34px}.hero-card-top{align-items:flex-start;gap:10px}.edit-btn{padding:9px 14px}.compact-stats{flex-wrap:nowrap}.stat{padding:0;gap:3px}.stats-bar{display:flex}.stat strong{font-size:1.22rem}.stat span{font-size:.78rem}.stats-grid{width:100%;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.mini-stat{padding:14px 10px;border-radius:18px}.mini-stat strong{font-size:1.28rem;margin-bottom:2px}.post-grid,.course-grid{grid-template-columns:1fr}.tabs{justify-content:flex-start}.tab{flex:0 0 auto;padding:6px 10px}.tab.active::after{left:10px;right:10px}.entry-card{padding:16px;flex-wrap:wrap}.entry-visual{width:100%}.logout-btn{width:100%;min-width:0}}
</style>
