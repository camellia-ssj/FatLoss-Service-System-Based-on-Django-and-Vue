<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel learn-panel">
        <div class="learn-toolbar-head">
          <div>
            <h3>课程学习</h3>
            <p class="muted">挑选训练课程、知识点和科学减脂内容</p>
          </div>
        </div>
        <div class="mode-tabs">
          <button :class="{ active: activeTab === 'courses' }" @click="activeTab = 'courses'">课程视频</button>
          <button :class="{ active: activeTab === 'articles' }" @click="activeTab = 'articles'">精选知识</button>
        </div>

        <div v-if="activeTab === 'courses'" class="learn-content">
          <div class="toolbar">
            <input class="learn-search" v-model="courseSearch" placeholder="搜索课程，例如 HIIT、瑜伽、饮食" @input="fetchCourses" />
            <div class="chip-row learn-chip-row">
              <button
                v-for="item in categories"
                :key="item.id"
                class="chip"
                :class="{ active: activeCategory === item.slug }"
                @click="selectCategory(item.slug)"
              >
                {{ item.icon }} {{ item.name }}
              </button>
            </div>
          </div>

          <div class="course-grid">
            <article class="course-card glass-panel" v-for="course in courses" :key="course.id" @click="goCourseDetail(course.id)">
              <img :src="course.thumbnail" :alt="course.title" />
              <div class="course-body">
                <div class="course-meta">
                  <span>{{ course.level }}</span>
                  <span>{{ course.duration }}</span>
                </div>
                <h3>{{ course.title }}</h3>
                <p class="muted">{{ course.description }}</p>
                <div class="course-footer">
                  <span>{{ course.views_display }} 次播放</span>
                  <span>{{ course.instructor?.name || '平台课程' }}</span>
                </div>
              </div>
            </article>
          </div>
        </div>

        <div v-else class="learn-content">
          <div class="toolbar">
            <input class="learn-search" v-model="articleSearch" placeholder="搜索知识，例如 代谢、补水、睡眠" />
            <div class="chip-row learn-chip-row">
              <button
                v-for="item in articleCategories"
                :key="item"
                class="chip"
                :class="{ active: activeArticleCategory === item }"
                @click="activeArticleCategory = item"
              >
                {{ item }}
              </button>
            </div>
          </div>

          <div class="article-list">
            <article class="article-item" v-for="article in filteredArticles" :key="article.id" @click="goArticleDetail(article.id)">
              <img v-if="article.image" :src="article.image" :alt="article.title" />
              <div class="article-copy">
                <strong>{{ article.icon }} {{ article.title }}</strong>
                <p class="muted">{{ article.excerpt }}</p>
                <div class="article-footer">
                  <span v-if="article.tag">{{ article.tag }}</span>
                  <span>{{ article.read_time }}</span>
                </div>
              </div>
            </article>
          </div>
        </div>
      </section>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const categories = ref([])
const courses = ref([])
const articles = ref([])
const activeTab = ref('courses')
const courseSearch = ref('')
const articleSearch = ref('')
const activeCategory = ref('all')
const activeArticleCategory = ref('全部')
const toast = ref('')

const articleCategories = computed(() => {
  const tags = articles.value.map((article) => article.tag).filter(Boolean)
  return ['全部', ...new Set(tags)]
})

const filteredArticles = computed(() => {
  const keyword = articleSearch.value.trim().toLowerCase()
  return articles.value.filter((article) => {
    const matchesCategory = activeArticleCategory.value === '全部' || article.tag === activeArticleCategory.value
    const text = `${article.title} ${article.excerpt} ${article.content || ''}`.toLowerCase()
    const matchesSearch = !keyword || text.includes(keyword)
    return matchesCategory && matchesSearch
  })
})

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const fetchCategories = async () => {
  const { data } = await api.get('/api/learn/categories/')
  categories.value = data
}

const fetchCourses = async () => {
  const params = new URLSearchParams()
  if (activeCategory.value) params.append('category', activeCategory.value)
  if (courseSearch.value) params.append('search', courseSearch.value)
  const { data } = await api.get(`/api/learn/courses/?${params.toString()}`)
  courses.value = data
}

const fetchArticles = async () => {
  const { data } = await api.get('/api/learn/articles/')
  articles.value = data
}

const selectCategory = (slug) => {
  activeCategory.value = slug
  fetchCourses()
}

const goCourseDetail = (id) => {
  router.push(`/learn/course/${id}`)
}

const goArticleDetail = (id) => {
  router.push(`/learn/article/${id}`)
}

onMounted(async () => {
  try {
    await Promise.all([fetchCategories(), fetchCourses(), fetchArticles()])
  } catch {
    flash('课程加载失败，请稍后重试')
  }
})
</script>

<style scoped>
.learn-panel {
  display: grid;
  gap: 16px;
  padding: 18px;
  background: #fff;
}

.mode-tabs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  padding: 4px;
  border-radius: 18px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.mode-tabs button {
  border: none;
  border-radius: 14px;
  padding: 11px 12px;
  background: transparent;
  color: var(--muted);
  font-weight: 600;
}

.mode-tabs button.active {
  color: #fff;
  background: #20c05c;
  box-shadow: 0 8px 18px rgba(34, 197, 94, 0.18);
}

.toolbar {
  display: grid;
  gap: 12px;
}

.learn-content {
  display: grid;
  gap: 14px;
  padding-top: 2px;
}

.learn-toolbar-head h3 {
  margin: 0;
  font-size: 1.05rem;
}

.learn-toolbar-head p {
  margin: 6px 0 0;
}

.learn-search {
  border-radius: 18px;
}

.learn-chip-row {
  flex-wrap: nowrap;
  overflow-x: auto;
  row-gap: 0;
  padding-bottom: 0;
}

.learn-chip-row .chip {
  flex: 0 0 auto;
  white-space: nowrap;
}

.course-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 14px;
}

.course-card {
  overflow: hidden;
  cursor: pointer;
  background: #fff;
  box-shadow: none;
}

.course-card img {
  width: 100%;
  aspect-ratio: 16 / 10;
  object-fit: cover;
}

.course-body {
  padding: 16px;
}

.course-body h3 {
  margin: 10px 0 8px;
  font-size: 1rem;
}

.course-meta,
.course-footer,
.article-footer {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}

.course-meta,
.course-footer {
  color: var(--muted);
  font-size: 0.8rem;
}

.article-list {
  display: grid;
  gap: 12px;
}

.article-item {
  overflow: hidden;
  border-radius: 18px;
  background: #f8fafc;
  border: 1px solid var(--line);
  cursor: pointer;
  transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}

.article-item:hover {
  transform: translateY(-2px);
  border-color: rgba(22, 163, 74, .28);
  box-shadow: 0 10px 24px rgba(15, 23, 42, .08);
}

.article-item img {
  width: 100%;
  aspect-ratio: 16 / 8;
  object-fit: cover;
}

.article-copy {
  display: grid;
  gap: 8px;
  padding: 14px;
}

.article-copy strong {
  line-height: 1.45;
}

.article-copy p {
  margin: 0;
  line-height: 1.65;
}

.article-footer {
  color: var(--muted);
  font-size: .8rem;
}

.article-footer span {
  flex: 0 0 auto;
}

@media (max-width: 720px) {
  .learn-panel {
    padding: 16px;
  }

  .course-grid {
    grid-template-columns: 1fr;
  }

  .course-meta,
  .course-footer,
  .article-footer {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
