<template>
  <AppShell>
    <div class="page-stack shop-page">
      <section class="glass-panel toolbar compact-panel">
        <div class="shop-toolbar-head">
          <div>
            <h3>减脂商城</h3>
            <p class="muted">挑选营养补剂、器材和轻食好物</p>
          </div>
          <button class="ghost-btn mini-btn" @click="goOrders">我的订单</button>
        </div>
        <input class="shop-search" v-model="search" placeholder="搜索商品，例如 蛋白粉、瑜伽垫、鸡胸肉" @input="fetchProducts" />
        <div class="chip-row shop-chip-row">
          <button
            v-for="category in categories"
            :key="category.id"
            class="chip"
            :class="{ active: activeCategory === category.slug }"
            @click="selectCategory(category.slug)"
          >
            {{ category.icon }} {{ category.name }}
          </button>
        </div>
      </section>

      <section class="product-grid">
        <article class="product-card glass-panel" v-for="product in products" :key="product.id" @click="goDetail(product.id)">
          <img :src="product.image" :alt="product.name" />
          <div class="product-body">
            <div class="product-meta responsive-row">
              <span>{{ product.category_name }}</span>
              <span>销量 {{ product.sales_display }}</span>
            </div>
            <h3>{{ product.name }}</h3>
            <p class="muted">{{ product.description }}</p>
            <div class="price-row responsive-row">
              <strong>¥{{ product.price }}</strong>
              <span v-if="product.original_price">¥{{ product.original_price }}</span>
            </div>
            <button class="primary-btn add-btn" @click.stop="addToCart(product)">加入购物车</button>
          </div>
        </article>
      </section>

      <button class="floating-cart" @click="toggleCartPanel">
        购物车
        <span>{{ cartCount }}</span>
      </button>

      <section class="floating-panel glass-panel" v-if="cartPanelOpen">
        <div class="panel-head">
          <h3>购物车</h3>
          <button class="ghost-btn mini-btn" @click="cartPanelOpen = false">收起</button>
        </div>
        <div v-if="cart.length" class="cart-list">
          <div class="cart-item" v-for="item in cart" :key="item.id">
            <div>
              <strong>{{ item.product.name }}</strong>
              <p class="muted">¥{{ item.product.price }} × {{ item.quantity }}</p>
            </div>
            <button class="soft-btn mini-btn" @click="removeCart(item.id)">删除</button>
          </div>
        </div>
        <div v-else class="empty-state">购物车还是空的</div>

        <div v-if="cart.length" class="cart-summary">
          <div>
            <span class="muted">商品数量</span>
            <strong>{{ cartCount }} 件</strong>
          </div>
          <div>
            <span class="muted">商品小计</span>
            <strong>¥{{ cartSubtotal }}</strong>
          </div>
        </div>

        <div class="address-entry">
          <div>
            <strong>收货地址</strong>
            <p class="muted">{{ selectedAddressText }}</p>
          </div>
          <button class="ghost-btn mini-btn" @click="goAddresses">管理地址</button>
        </div>

        <div class="checkout-row">
          <select v-model="paymentMethod">
            <option value="wechat">微信支付</option>
            <option value="alipay">支付宝</option>
            <option value="card">银行卡</option>
          </select>
          <button class="primary-btn" @click="createOrder">提交订单</button>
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
const products = ref([])
const cart = ref([])
const addresses = ref([])
const search = ref('')
const activeCategory = ref('all')
const selectedAddress = ref(null)
const paymentMethod = ref('wechat')
const cartPanelOpen = ref(false)
const toast = ref('')

const cartCount = computed(() => cart.value.reduce((sum, item) => sum + Number(item.quantity), 0))
const cartSubtotal = computed(() => cart.value.reduce((sum, item) => {
  return sum + Number(item.product.price) * Number(item.quantity)
}, 0).toFixed(2))
const defaultAddress = computed(() => addresses.value.find((item) => item.is_default) || addresses.value[0] || null)
const selectedAddressText = computed(() => {
  if (!defaultAddress.value) return '还没有收货地址，请先添加'
  return `${defaultAddress.value.name} ${defaultAddress.value.phone}`
})

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const fetchCategories = async () => {
  const { data } = await api.get('/api/shop/categories/')
  categories.value = data
}

const fetchProducts = async () => {
  const params = new URLSearchParams()
  if (activeCategory.value) params.append('category', activeCategory.value)
  if (search.value) params.append('search', search.value)
  const { data } = await api.get(`/api/shop/products/?${params.toString()}`)
  products.value = data
}

const fetchCart = async () => {
  const { data } = await api.get('/api/shop/cart/')
  cart.value = data
}

const fetchAddresses = async () => {
  const { data } = await api.get('/api/shop/addresses/')
  addresses.value = data
  selectedAddress.value = defaultAddress.value?.id || null
}

const selectCategory = (slug) => {
  activeCategory.value = slug
  fetchProducts()
}

const goDetail = (id) => {
  router.push(`/shop/product/${id}`)
}

const toggleCartPanel = async () => {
  cartPanelOpen.value = !cartPanelOpen.value
  if (cartPanelOpen.value) {
    await Promise.all([fetchCart(), fetchAddresses()])
  }
}

const addToCart = async (product) => {
  await api.post('/api/shop/cart/add/', { product_id: product.id, quantity: 1 })
  flash('已加入购物车')
  cartPanelOpen.value = true
  await fetchCart()
}

const removeCart = async (id) => {
  await api.delete(`/api/shop/cart/${id}/`)
  flash('已移除商品')
  await fetchCart()
}

const goAddresses = () => {
  router.push('/shop/addresses')
}

const goOrders = () => {
  router.push('/shop/orders')
}

const createOrder = async () => {
  if (!cart.value.length) return flash('购物车为空')
  await fetchAddresses()
  if (!selectedAddress.value) return flash('请先添加收货地址')
  const { data } = await api.post('/api/shop/orders/', {
    address_id: selectedAddress.value,
    payment_method: paymentMethod.value,
    items: cart.value.map((item) => ({ product_id: item.product.id, quantity: item.quantity }))
  })
  flash('下单成功')
  await Promise.all([fetchCart(), fetchProducts()])
  router.push(`/shop/orders/${data.id}`)
}

onMounted(async () => {
  await Promise.all([fetchCategories(), fetchProducts(), fetchCart(), fetchAddresses()])
})
</script>

<style scoped>
.shop-page {
  position: relative;
}

.compact-panel {
  padding: 18px;
  background: #fff;
}

.toolbar {
  display: grid;
  gap: 14px;
}

.shop-toolbar-head h3 {
  margin: 0;
  font-size: 1.05rem;
}

.shop-toolbar-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.shop-toolbar-head p {
  margin: 6px 0 0;
}

.shop-search {
  border-radius: 18px;
}

.shop-chip-row {
  flex-wrap: wrap;
  row-gap: 10px;
  padding-bottom: 0;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.product-card {
  overflow: hidden;
  background: #fff;
  cursor: pointer;
}

.product-card img {
  width: 100%;
  aspect-ratio: 1 / 0.9;
  object-fit: cover;
}

.product-body {
  padding: 16px;
}

.product-body h3 {
  margin: 10px 0 8px;
  font-size: 1rem;
}

.responsive-row,
.panel-head,
.cart-item,
.address-entry {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.product-meta {
  color: var(--muted);
  font-size: 0.8rem;
}

.price-row {
  margin: 14px 0;
}

.price-row strong {
  font-size: 1.2rem;
  color: var(--mint);
}

.price-row span {
  color: var(--muted);
  text-decoration: line-through;
}

.floating-cart {
  position: fixed;
  right: max(14px, calc((100vw - 720px) / 2 + 14px));
  bottom: calc(var(--bottom-nav-height) + 24px);
  border: none;
  border-radius: 999px;
  background: #1db954;
  color: #fff;
  padding: 14px 18px;
  box-shadow: 0 16px 28px rgba(34, 197, 94, 0.24);
  display: flex;
  gap: 8px;
  align-items: center;
  z-index: 41;
}

.floating-cart span {
  min-width: 24px;
  height: 24px;
  border-radius: 999px;
  background: rgba(255,255,255,.18);
  display: grid;
  place-items: center;
}

.floating-panel {
  position: fixed;
  right: max(12px, calc((100vw - 720px) / 2 + 12px));
  bottom: calc(var(--bottom-nav-height) + 78px);
  width: min(360px, calc(100vw - 24px));
  max-height: 68vh;
  overflow: auto;
  padding: 16px;
  background: rgba(255,255,255,.98);
  z-index: 42;
}

.cart-list,
.cart-summary,
.address-entry,
.checkout-row {
  display: grid;
  gap: 12px;
  margin-top: 14px;
}

.cart-item,
.address-entry {
  padding: 12px;
  border-radius: 16px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.cart-item > div {
  min-width: 0;
}

.cart-item strong {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cart-summary {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.cart-summary > div {
  padding: 12px;
  border-radius: 16px;
  background: #edf9f1;
}

.cart-summary span,
.cart-summary strong {
  display: block;
}

.cart-summary strong {
  margin-top: 5px;
  color: var(--mint);
}

.address-entry {
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
}

.address-entry p {
  margin: 6px 0 0;
}

.mini-btn {
  width: auto;
}

@media (max-width: 720px) {
  .product-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .floating-cart {
    right: 12px;
  }

  .floating-panel {
    right: 12px;
  }

  .shop-chip-row {
    flex-wrap: nowrap;
    row-gap: 0;
    padding-bottom: 2px;
  }

  .shop-toolbar-head p {
    font-size: 0.88rem;
  }
}
</style>
