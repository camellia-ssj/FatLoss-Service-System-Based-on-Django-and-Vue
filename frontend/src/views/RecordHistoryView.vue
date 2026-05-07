<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel list-shell">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="section-head">
          <div>
            <h2>全部记录</h2>
            <p class="muted">查看某一项身体指标的完整历史</p>
          </div>
        </div>
        <div class="chip-row section-gap">
          <button v-for="tab in recordTabs" :key="tab.type" class="chip" :class="{ active: activeType === tab.type }" @click="activeType = tab.type">{{ tab.label }}</button>
        </div>
        <div class="full-list" v-if="filteredRecords.length">
          <div class="full-item" v-for="record in filteredRecords" :key="record.id">
            <div>
              <strong>{{ formatValue(record) }} {{ activeTabInfo.unit }}</strong>
              <p class="muted">{{ record.date }}</p>
            </div>
            <button class="delete-btn" @click="removeRecord(record.id)">删除</button>
          </div>
        </div>
        <div v-else class="empty-state">暂无记录</div>
      </section>
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'

const route = useRoute()
const router = useRouter()
const records = ref([])
const recordTabs = [
  { type: 'height', label: '身高', unit: 'cm' },
  { type: 'weight', label: '体重', unit: 'kg' },
  { type: 'bodyfat', label: '体脂', unit: '%' },
  { type: 'bust', label: '胸围', unit: 'cm' },
  { type: 'waist', label: '腰围', unit: 'cm' },
  { type: 'hip', label: '臀围', unit: 'cm' }
]
const activeType = ref(route.query.type || 'weight')
const activeTabInfo = computed(() => recordTabs.find((item) => item.type === activeType.value) || recordTabs[0])
const filteredRecords = computed(() => records.value.filter((item) => item.record_type === activeType.value))
const fetchRecords = async () => { records.value = (await api.get('/api/core/records/?days=365')).data }
const removeRecord = async (id) => { await api.delete(`/api/core/records/${id}/`); await fetchRecords() }
const formatValue = (record) => Number(record.value) % 1 === 0 ? Number(record.value).toFixed(0) : Number(record.value).toFixed(1)
onMounted(fetchRecords)
</script>

<style scoped>
.list-shell{padding:16px;background:#fff}.nav-back{border:none;background:transparent;display:inline-flex;align-items:center;gap:4px;color:#2f3b4b;padding:0}.nav-back span{font-size:1.6rem;line-height:1}.nav-back em{font-style:normal;font-size:.92rem}.section-head h2,.section-head p{margin:0}.section-gap{margin-top:14px}.full-list{display:grid;gap:12px;margin-top:16px}.full-item{padding:14px;border-radius:16px;background:#f8fafc;border:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:12px}.full-item p{margin:6px 0 0}.delete-btn{border:none;background:#ffe8e8;color:#d93025;border-radius:999px;padding:8px 14px}
</style>
