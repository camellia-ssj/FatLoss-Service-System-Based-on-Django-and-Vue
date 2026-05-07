<template>
  <AppShell>
    <div class="order-detail-page" v-if="order">
      <header class="detail-header">
        <button class="back-btn" @click="router.back()" aria-label="返回">‹</button>
        <h2>订单详情</h2>
      </header>

      <section class="glass-panel detail-card order-status-card">
        <div>
          <span class="muted">订单状态</span>
          <strong>{{ statusText(order.status) }}</strong>
        </div>
        <p class="muted">订单号：{{ order.order_no }}</p>
        <p class="muted">下单时间：{{ formatDate(order.created_at) }}</p>
      </section>

      <section class="glass-panel detail-card" v-if="order.address_detail">
        <h3>收货信息</h3>
        <div class="address-box">
          <strong>{{ order.address_detail.name }}，{{ order.address_detail.phone }}</strong>
          <p>{{ order.address_detail.address }}</p>
        </div>
      </section>

      <section class="glass-panel detail-card">
        <h3>商品明细</h3>
        <div class="item-list">
          <div class="order-item" v-for="item in order.items" :key="item.id">
            <img :src="item.product_image" :alt="item.product_name" />
            <div>
              <strong>{{ item.product_name }}</strong>
              <p class="muted">¥{{ item.price }} × {{ item.quantity }}</p>
            </div>
          </div>
        </div>
      </section>

      <section class="glass-panel detail-card">
        <h3>费用信息</h3>
        <div class="amount-list">
          <div><span>商品小计</span><strong>¥{{ order.subtotal }}</strong></div>
          <div><span>运费</span><strong>¥{{ order.shipping }}</strong></div>
          <div><span>支付方式</span><strong>{{ paymentText(order.payment_method) }}</strong></div>
          <div class="total-row"><span>实付金额</span><strong>¥{{ order.total }}</strong></div>
        </div>
      </section>

      <section class="detail-actions">
        <button class="ghost-btn" @click="router.push('/shop/orders')">返回订单列表</button>
        <button v-if="canCancel" class="cancel-btn" @click="cancelOrder">取消订单</button>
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
const order = ref(null)
const toast = ref('')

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

const canCancel = computed(() => ['pending', 'paid'].includes(order.value?.status))

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const fetchOrder = async () => {
  const { data } = await api.get(`/api/shop/orders/${route.params.id}/`)
  order.value = data
}

const cancelOrder = async () => {
  if (!window.confirm('确认取消这个订单吗？')) return
  try {
    const { data } = await api.patch(`/api/shop/orders/${route.params.id}/`, { action: 'cancel' })
    order.value = data
    flash('订单已取消')
  } catch (error) {
    flash(error.response?.data?.detail || '取消订单失败')
  }
}

const statusText = (status) => statusMap[status] || status
const paymentText = (payment) => paymentMap[payment] || payment
const formatDate = (value) => {
  if (!value) return ''
  return new Date(value).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(fetchOrder)
</script>

<style scoped>
.order-detail-page {
  min-height: calc(100vh - var(--bottom-nav-height) - 36px);
  display: grid;
  align-content: start;
  gap: 12px;
}

.detail-header {
  position: sticky;
  top: 0;
  display: grid;
  grid-template-columns: 44px 1fr 44px;
  align-items: center;
  min-height: 46px;
  background: rgba(251, 252, 254, 0.96);
  z-index: 2;
}

.detail-header h2 {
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

.detail-card {
  display: grid;
  gap: 12px;
  padding: 14px;
  background: #fff;
  border-radius: 12px;
}

.detail-card h3 {
  margin: 0;
  font-size: 1rem;
}

.order-status-card strong {
  display: block;
  margin-top: 6px;
  color: var(--mint);
  font-size: 1.28rem;
}

.order-status-card p {
  margin: 0;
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

.item-list {
  display: grid;
  gap: 10px;
}

.order-item {
  display: grid;
  grid-template-columns: 62px minmax(0, 1fr);
  gap: 10px;
  align-items: center;
}

.order-item img {
  width: 62px;
  height: 62px;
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

.amount-list {
  display: grid;
  gap: 10px;
}

.amount-list div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  color: var(--muted);
}

.amount-list strong {
  color: var(--text);
}

.total-row {
  padding-top: 10px;
  border-top: 1px solid var(--line);
}

.total-row strong {
  color: var(--mint);
  font-size: 1.18rem;
}

.detail-actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.detail-actions .ghost-btn {
  border-radius: 12px;
}

.cancel-btn {
  border: none;
  border-radius: 12px;
  padding: 13px 18px;
  color: #fff;
  background: linear-gradient(180deg, #ff8a8a 0%, #ef4444 100%);
  font-weight: 700;
  box-shadow: 0 8px 18px rgba(239, 68, 68, 0.2);
}
</style>
