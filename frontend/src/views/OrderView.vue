<template>
  <AppShell>
    <div class="orders-page">
      <header class="orders-header">
        <button class="back-btn" @click="router.back()" aria-label="返回">‹</button>
        <h2>我的订单</h2>
      </header>

      <section class="order-list" v-if="orders.length">
        <article class="order-card" :class="{ fresh: String(order.id) === createdId }" v-for="order in orders" :key="order.id">
          <div class="order-head">
            <div>
              <strong>{{ order.order_no }}</strong>
              <p class="muted">{{ formatDate(order.created_at) }}</p>
            </div>
            <span class="status-pill">{{ statusText(order.status) }}</span>
          </div>

          <div class="item-list">
            <div class="order-item" v-for="item in order.items" :key="item.id">
              <img :src="item.product_image" :alt="item.product_name" />
              <div>
                <strong>{{ item.product_name }}</strong>
                <p class="muted">¥{{ item.price }} × {{ item.quantity }}</p>
              </div>
            </div>
          </div>

          <div class="address-box" v-if="order.address_detail">
            <strong>{{ order.address_detail.name }}，{{ order.address_detail.phone }}</strong>
            <p>{{ order.address_detail.address }}</p>
          </div>

          <div class="amount-grid">
            <div>
              <span>商品小计</span>
              <strong>¥{{ order.subtotal }}</strong>
            </div>
            <div>
              <span>运费</span>
              <strong>¥{{ order.shipping }}</strong>
            </div>
            <div>
              <span>支付方式</span>
              <strong>{{ paymentText(order.payment_method) }}</strong>
            </div>
            <div>
              <span>实付</span>
              <strong class="total">¥{{ order.total }}</strong>
            </div>
          </div>

          <div class="order-actions">
            <button class="ghost-btn detail-btn" @click="router.push(`/shop/orders/${order.id}`)">查看详情</button>
          </div>
        </article>
      </section>

      <div v-else class="empty-state order-empty">
        还没有订单
        <button class="primary-btn" @click="router.push('/shop')">去商城逛逛</button>
      </div>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const route = useRoute()
const router = useRouter()
const orders = ref([])
const toast = ref('')
const createdId = String(route.query.created || '')

const statusMap = {
  pending: '待付款',
  paid: '已付款',
  shipping: '配送中',
  completed: '已完成',
  cancelled: '已取消'
}

const paymentMap = {
  wechat: '微信支付',
  alipay: '支付宝',
  card: '银行卡'
}

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const fetchOrders = async () => {
  const { data } = await api.get('/api/shop/orders/')
  orders.value = data
  if (createdId) flash('订单提交成功')
}

const statusText = (status) => statusMap[status] || status
const paymentText = (payment) => paymentMap[payment] || payment
const formatDate = (value) => {
  if (!value) return ''
  return new Date(value).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(fetchOrders)
</script>

<style scoped>
.orders-page {
  min-height: calc(100vh - var(--bottom-nav-height) - 36px);
  display: grid;
  align-content: start;
  gap: 12px;
}

.orders-header {
  position: sticky;
  top: 0;
  display: grid;
  grid-template-columns: 44px 1fr 44px;
  align-items: center;
  min-height: 46px;
  background: rgba(251, 252, 254, 0.96);
  z-index: 2;
}

.orders-header h2 {
  margin: 0;
  text-align: center;
  font-size: 1.05rem;
  font-weight: 700;
}

.back-btn {
  width: 38px;
  height: 38px;
  border: none;
  background: transparent;
  color: #334155;
  font-size: 2rem;
  line-height: 1;
}

.order-list {
  display: grid;
  gap: 12px;
}

.order-card {
  display: grid;
  gap: 14px;
  padding: 14px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 12px;
  box-shadow: var(--shadow);
}

.order-card.fresh {
  border-color: rgba(34, 197, 94, 0.42);
}

.order-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.order-head p {
  margin: 6px 0 0;
}

.status-pill {
  flex: 0 0 auto;
  padding: 5px 9px;
  border-radius: 999px;
  background: #edf9f1;
  color: var(--mint);
  font-size: 0.78rem;
  font-weight: 700;
}

.item-list {
  display: grid;
  gap: 10px;
}

.order-item {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr);
  gap: 10px;
  align-items: center;
}

.order-item img {
  width: 56px;
  height: 56px;
  border-radius: 10px;
  object-fit: cover;
  background: #f8fafc;
}

.order-item strong {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.order-item p {
  margin: 6px 0 0;
}

.address-box {
  padding: 12px;
  border-radius: 10px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.address-box p {
  margin: 7px 0 0;
  line-height: 1.5;
}

.amount-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.amount-grid span,
.amount-grid strong {
  display: block;
}

.amount-grid span {
  color: var(--muted);
  font-size: 0.82rem;
}

.amount-grid strong {
  margin-top: 5px;
}

.amount-grid .total {
  color: var(--mint);
  font-size: 1.12rem;
}

.order-empty {
  display: grid;
  gap: 14px;
}

.order-actions {
  display: flex;
  justify-content: flex-end;
}

.detail-btn {
  width: auto;
  padding: 9px 14px;
  border-radius: 10px;
}
</style>
