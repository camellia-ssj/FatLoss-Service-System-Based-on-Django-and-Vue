<template>
  <AppShell>
    <div class="page-stack" v-if="product">
      <section class="glass-panel hero-card">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="media-shell">
          <img :src="product.image" :alt="product.name" class="cover" />
        </div>
        <div class="hero-copy">
          <p class="muted">{{ product.category_name }} · 评分 {{ product.rating }}</p>
          <h2>{{ product.name }}</h2>
          <div class="price-row">
            <strong>¥{{ product.price }}</strong>
            <span v-if="product.original_price">¥{{ product.original_price }}</span>
          </div>
        </div>
      </section>

      <section class="glass-panel detail-card">
        <h3>商品详情</h3>
        <p>{{ product.full_description || product.description }}</p>
        <div class="spec-row" v-if="normalizedSpecs.length">
          <div class="spec-card" v-for="spec in normalizedSpecs" :key="`${spec.label}-${spec.value}`">
            <small>{{ spec.label }}</small>
            <strong>{{ spec.value }}</strong>
          </div>
        </div>
        <div class="buy-bar">
          <div>
            <strong>立即购买</strong>
            <p class="muted">支持加入购物车后统一结算</p>
          </div>
          <button class="primary-btn" @click="addToCart">加入购物车</button>
        </div>
      </section>

      <section class="glass-panel detail-card">
        <h3>商品评价</h3>
        <div class="review-list" v-if="product.reviews?.length">
          <div class="review-item" v-for="review in product.reviews" :key="review.id">
            <div class="review-head">
              <div class="review-avatar" :style="avatarStyle(review.avatar)">
                <span v-if="!review.avatar">{{ review.name?.slice(0, 1) || 'U' }}</span>
              </div>
              <div>
                <strong>{{ review.name }}</strong>
                <p class="muted">{{ review.date }}</p>
              </div>
            </div>
            <p>{{ review.content }}</p>
          </div>
        </div>
        <div v-else class="empty-state">还没有评价</div>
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
const product = ref(null)
const toast = ref('')
const avatarStyle = (url) => url ? ({ backgroundImage: `url(${url})` }) : {}
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }

const normalizedSpecs = computed(() => {
  const specs = product.value?.specs || []
  if (!Array.isArray(specs)) return []
  return specs.map((item) => {
    if (typeof item === 'string') {
      const [label, ...rest] = item.split(':')
      return { label: label || '参数', value: rest.join(':') || item }
    }
    if (item && typeof item === 'object') {
      return { label: item.label || '参数', value: item.value || '' }
    }
    return { label: '参数', value: String(item) }
  })
})

const fetchProduct = async () => {
  product.value = (await api.get(`/api/shop/products/${route.params.id}/`)).data
}

const addToCart = async () => {
  await api.post('/api/shop/cart/add/', { product_id: product.value.id, quantity: 1 })
  flash('已加入购物车')
}

onMounted(fetchProduct)
</script>

<style scoped>
.hero-card,.detail-card { padding: 16px; background: #fff; }
.nav-back { border: none; background: transparent; display: inline-flex; align-items: center; gap: 4px; color: #2f3b4b; padding: 0; }
.nav-back span { font-size: 1.6rem; line-height: 1; }
.nav-back em { font-style: normal; font-size: .92rem; }
.media-shell { margin-top: 12px; border-radius: 24px; overflow: hidden; background: #f8fafc; }
.cover { width: 100%; aspect-ratio: 1 / 0.9; object-fit: cover; display: block; }
.hero-copy { margin-top: 14px; }
.hero-copy h2,.detail-card h3 { margin: 6px 0; }
.price-row { display: flex; gap: 10px; align-items: center; }
.price-row strong { font-size: 1.45rem; color: var(--mint); }
.price-row span { color: var(--muted); text-decoration: line-through; }
.spec-row,.review-list { display: grid; gap: 10px; margin: 14px 0; }
.spec-row { grid-template-columns: repeat(auto-fit, minmax(120px,1fr)); }
.spec-card { padding: 12px; border-radius: 16px; background: #eef8f1; color: #165c37; }
.spec-card small { display: block; color: #3b7a55; margin-bottom: 6px; }
.buy-bar { display: flex; justify-content: space-between; align-items: center; gap: 14px; padding: 14px; border-radius: 18px; background: #f8fafc; }
.review-item { padding: 14px; border-radius: 16px; background: #f8fafc; border: 1px solid var(--line); }
.review-head { display: flex; gap: 12px; align-items: center; }
.review-avatar { width: 40px; height: 40px; border-radius: 14px; background: linear-gradient(180deg,#dcfce7,#bbf7d0); background-size: cover; background-position: center; display: grid; place-items: center; color: #15803d; font-weight: 700; }
</style>
