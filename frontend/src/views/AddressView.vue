<template>
  <AppShell>
    <div class="address-page">
      <header class="address-header">
        <button class="back-btn" @click="router.back()" aria-label="返回">‹</button>
        <h2>收货地址</h2>
      </header>

      <section class="address-list" v-if="addresses.length">
        <article class="address-card" :class="{ pinned: item.is_pinned }" v-for="item in addresses" :key="item.id">
          <button class="remove-btn" @click="removeAddress(item)" aria-label="删除地址">×</button>
          <div class="address-main">
            <strong>
              {{ item.name }}，{{ item.phone }}
              <span v-if="item.is_pinned" class="pinned-tag">已置顶</span>
            </strong>
            <p>{{ item.address }}</p>
          </div>
          <div class="address-actions">
            <button class="default-btn" :class="{ active: item.is_default }" @click="setDefault(item)">
              <span>{{ item.is_default ? '✓' : '' }}</span>
              {{ item.is_default ? '已默认' : '设默认' }}
            </button>
            <div class="action-links">
              <button @click="togglePinned(item)">{{ item.is_pinned ? '取消置顶' : '置顶' }}</button>
              <button @click="copyAddress(item)">复制</button>
              <button @click="editAddress(item)">修改</button>
            </div>
          </div>
        </article>
      </section>

      <div v-else class="empty-state address-empty">还没有收货地址</div>

      <button class="primary-btn add-address-btn" @click="openCreate">＋ 添加收货地址</button>

      <div class="sheet-mask" v-if="editing">
        <section class="address-sheet">
          <div class="sheet-head">
            <h3>{{ form.id ? '修改收货地址' : '添加收货地址' }}</h3>
            <button class="remove-btn" @click="closeSheet" aria-label="关闭">×</button>
          </div>
          <div class="form-grid">
            <input v-model.trim="form.name" placeholder="收件人" />
            <input v-model.trim="form.phone" placeholder="手机号" />
            <textarea v-model.trim="form.address" rows="4" placeholder="详细地址" />
            <label class="default-check">
              <input v-model="form.is_default" type="checkbox" />
              <span>设为默认地址</span>
            </label>
            <button class="primary-btn" @click="saveAddress">{{ form.id ? '保存修改' : '保存地址' }}</button>
          </div>
        </section>
      </div>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const addresses = ref([])
const editing = ref(false)
const toast = ref('')
const form = reactive({
  id: null,
  name: '',
  phone: '',
  address: '',
  is_default: true
})

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2200)
}

const resetForm = () => {
  form.id = null
  form.name = ''
  form.phone = ''
  form.address = ''
  form.is_default = !addresses.value.length
}

const fetchAddresses = async () => {
  const { data } = await api.get('/api/shop/addresses/')
  addresses.value = [...data].sort((a, b) => {
    if (Number(b.is_pinned) !== Number(a.is_pinned)) return Number(b.is_pinned) - Number(a.is_pinned)
    return new Date(b.created_at) - new Date(a.created_at)
  })
}

const openCreate = () => {
  resetForm()
  editing.value = true
}

const editAddress = (item) => {
  form.id = item.id
  form.name = item.name
  form.phone = item.phone
  form.address = item.address
  form.is_default = item.is_default
  editing.value = true
}

const closeSheet = () => {
  editing.value = false
}

const saveAddress = async () => {
  if (!form.name || !form.phone || !form.address) return flash('请完整填写地址信息')
  const payload = {
    name: form.name,
    phone: form.phone,
    address: form.address,
    is_default: form.is_default
  }

  if (form.id) {
    await api.put(`/api/shop/addresses/${form.id}/`, payload)
    flash('地址已修改')
  } else {
    await api.post('/api/shop/addresses/', payload)
    flash('地址已添加')
  }

  editing.value = false
  await fetchAddresses()
}

const setDefault = async (item) => {
  if (item.is_default) return
  await api.put(`/api/shop/addresses/${item.id}/`, { is_default: true })
  flash('已设为默认地址')
  await fetchAddresses()
}

const togglePinned = async (item) => {
  await api.put(`/api/shop/addresses/${item.id}/`, { is_pinned: !item.is_pinned })
  flash(item.is_pinned ? '已取消置顶' : '已置顶')
  await fetchAddresses()
}

const copyAddress = async (item) => {
  const text = `${item.name} ${item.phone} ${item.address}`
  try {
    await navigator.clipboard.writeText(text)
    flash('地址已复制')
  } catch (error) {
    flash(text)
  }
}

const removeAddress = async (item) => {
  if (!window.confirm('确认删除这个收货地址吗？')) return
  await api.delete(`/api/shop/addresses/${item.id}/`)
  flash('地址已删除')
  await fetchAddresses()
}

onMounted(fetchAddresses)
</script>

<style scoped>
.address-page {
  min-height: calc(100vh - var(--bottom-nav-height) - 36px);
  display: grid;
  align-content: start;
  gap: 12px;
}

.address-header {
  position: sticky;
  top: 0;
  display: grid;
  grid-template-columns: 44px 1fr 44px;
  align-items: center;
  min-height: 46px;
  background: rgba(251, 252, 254, 0.96);
  z-index: 2;
}

.address-header h2 {
  margin: 0;
  text-align: center;
  font-size: 1.05rem;
  font-weight: 700;
}

.back-btn,
.remove-btn,
.action-links button,
.default-btn {
  border: none;
  background: transparent;
  color: var(--text);
}

.back-btn {
  width: 38px;
  height: 38px;
  padding: 0;
  font-size: 2rem;
  line-height: 1;
  color: #334155;
}

.address-list {
  display: grid;
  gap: 10px;
}

.address-card {
  position: relative;
  display: grid;
  gap: 14px;
  padding: 16px 12px 12px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 8px;
}

.address-card.pinned {
  border-color: rgba(34, 197, 94, 0.32);
}

.remove-btn {
  position: absolute;
  top: 8px;
  right: 10px;
  width: 28px;
  height: 28px;
  color: #a4abb7;
  font-size: 1.4rem;
  line-height: 1;
}

.address-main {
  padding-right: 30px;
}

.address-main strong {
  display: block;
  font-size: 0.98rem;
  line-height: 1.5;
}

.address-main p {
  margin: 8px 0 0;
  line-height: 1.55;
}

.pinned-tag {
  display: inline-flex;
  align-items: center;
  height: 20px;
  margin-left: 6px;
  padding: 0 7px;
  border-radius: 999px;
  background: #edf9f1;
  color: var(--mint);
  font-size: 0.72rem;
  font-weight: 600;
  vertical-align: 1px;
}

.address-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.default-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 0;
  color: var(--muted);
}

.default-btn span {
  width: 17px;
  height: 17px;
  border: 1px solid #cbd5e1;
  border-radius: 999px;
  display: grid;
  place-items: center;
  font-size: 0.72rem;
  line-height: 1;
}

.default-btn.active {
  color: var(--mint);
}

.default-btn.active span {
  color: #fff;
  background: var(--mint);
  border-color: var(--mint);
}

.action-links {
  display: inline-flex;
  gap: 0;
}

.action-links button {
  padding: 0 10px;
  color: #5f6673;
  border-right: 1px solid var(--line);
}

.action-links button:last-child {
  padding-right: 0;
  border-right: none;
}

.add-address-btn {
  position: fixed;
  left: max(12px, calc((100vw - 720px) / 2 + 12px));
  right: max(12px, calc((100vw - 720px) / 2 + 12px));
  bottom: calc(var(--bottom-nav-height) + 18px);
  border-radius: 8px;
  z-index: 41;
}

.address-empty {
  margin-top: 18px;
}

.sheet-mask {
  position: fixed;
  inset: 0;
  display: grid;
  align-items: end;
  background: rgba(15, 23, 42, 0.22);
  z-index: 60;
}

.address-sheet {
  width: min(720px, 100%);
  margin: 0 auto;
  padding: 18px 14px calc(var(--bottom-nav-height) + 22px);
  border-radius: 20px 20px 0 0;
  background: #fff;
}

.sheet-head {
  position: relative;
  margin-bottom: 14px;
}

.sheet-head h3 {
  margin: 0;
  text-align: center;
  font-size: 1rem;
}

.form-grid {
  display: grid;
  gap: 12px;
}

.default-check {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text);
}

.default-check input {
  width: 18px;
  height: 18px;
  accent-color: var(--mint);
}
</style>
