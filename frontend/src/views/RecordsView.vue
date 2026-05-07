<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel list-shell">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="section-head">
          <div>
            <h2>数据追踪</h2>
            <p class="muted">只记录身体指标，BMI 会根据最新身高和体重自动计算</p>
          </div>
          <button class="ghost-btn mini-btn" @click="router.push(`/me/records/history?type=${activeType}`)">查看全部历史数据</button>
        </div>

        <div class="metric-grid">
          <button v-for="tab in recordTabs" :key="tab.type" class="metric-card" :class="{ active: activeType === tab.type }" @click="activeType = tab.type">
            <span class="metric-icon">{{ tab.icon }}</span>
            <strong>{{ tab.label }}</strong>
            <small>{{ tab.unit }}</small>
          </button>
        </div>

        <div class="tracker-form">
          <input v-model="recordValue" :placeholder="activeTabInfo.placeholder" />
          <button class="primary-btn" @click="saveRecord">保存记录</button>
        </div>

        <section class="bmi-card glass-panel">
          <div><p class="muted">当前 BMI</p><strong>{{ bmiDisplay }}</strong></div>
          <span class="bmi-note">根据最新身高与体重自动计算</span>
        </section>

        <RecordChart :title="`${activeTabInfo.label}趋势`" :points="chartPoints" :secondary-points="bmiTrendPoints" :primary-legend="activeTabInfo.label" secondary-legend="BMI趋势" />
      </section>
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import RecordChart from '@/components/RecordChart.vue'

const router = useRouter()
const records = ref([])
const activeType = ref('weight')
const recordValue = ref('')
const recordTabs = [
  { type: 'height', label: '身高', placeholder: '输入身高，例如 165', unit: 'cm', icon: '↕' },
  { type: 'weight', label: '体重', placeholder: '输入体重，例如 58.5', unit: 'kg', icon: '◔' },
  { type: 'bodyfat', label: '体脂', placeholder: '输入体脂率，例如 22.1', unit: '%', icon: '◑' },
  { type: 'bust', label: '胸围', placeholder: '输入胸围，例如 84', unit: 'cm', icon: '◒' },
  { type: 'waist', label: '腰围', placeholder: '输入腰围，例如 68', unit: 'cm', icon: '◎' },
  { type: 'hip', label: '臀围', placeholder: '输入臀围，例如 92', unit: 'cm', icon: '◓' }
]
const activeTabInfo = computed(() => recordTabs.find((item) => item.type === activeType.value) || recordTabs[0])
const filteredRecords = computed(() => records.value.filter((item) => item.record_type === activeType.value))
const latestHeight = computed(() => records.value.find((item) => item.record_type === 'height'))
const latestWeight = computed(() => records.value.find((item) => item.record_type === 'weight'))
const bmiValue = computed(() => {
  const height = Number(latestHeight.value?.value)
  const weight = Number(latestWeight.value?.value)
  if (!height || !weight) return null
  const heightMeter = height / 100
  if (!heightMeter) return null
  return (weight / (heightMeter * heightMeter)).toFixed(1)
})
const bmiDisplay = computed(() => bmiValue.value || '待计算')
const buildBmiByDate = computed(() => {
  const heightByDate = Object.fromEntries(records.value.filter((item) => item.record_type === 'height').map((item) => [item.date, Number(item.value)]))
  const weightByDate = Object.fromEntries(records.value.filter((item) => item.record_type === 'weight').map((item) => [item.date, Number(item.value)]))
  return Object.keys(weightByDate).reduce((result, date) => {
    const weight = weightByDate[date]
    const height = heightByDate[date] || latestHeight.value?.value
    const heightMeter = Number(height) / 100
    if (weight && heightMeter) result[date] = Number((weight / (heightMeter * heightMeter)).toFixed(1))
    return result
  }, {})
})
const chartPoints = computed(() => filteredRecords.value.slice(0, 8).reverse().map((item) => ({ label: item.date.slice(5), value: Number(item.value) })))
const bmiTrendPoints = computed(() => !['height', 'weight'].includes(activeType.value) ? [] : filteredRecords.value.slice(0, 8).reverse().map((item) => ({ label: item.date.slice(5), value: buildBmiByDate.value[item.date] })).filter((item) => item.value))
const fetchRecords = async () => { records.value = (await api.get('/api/core/records/?days=90')).data }
const saveRecord = async () => {
  if (!recordValue.value) return
  await api.post('/api/core/records/', { record_type: activeType.value, value: recordValue.value, date: new Date().toISOString().slice(0, 10), note: '' })
  recordValue.value = ''
  await fetchRecords()
}
onMounted(fetchRecords)
</script>

<style scoped>
.list-shell{padding:16px;background:#fff}.nav-back{border:none;background:transparent;display:inline-flex;align-items:center;gap:4px;color:#2f3b4b;padding:0}.nav-back span{font-size:1.6rem;line-height:1}.nav-back em{font-style:normal;font-size:.92rem}.section-head{display:flex;justify-content:space-between;gap:12px;align-items:center}.section-head h2,.section-head p{margin:0}
.metric-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:16px}.metric-card{border:1px solid var(--line);border-radius:18px;background:#f8fafc;padding:14px 12px;display:grid;gap:6px;text-align:left}.metric-card.active{border-color:rgba(29,185,84,.35);background:linear-gradient(135deg,#f3fdf7,#ecfff3);box-shadow:0 10px 22px rgba(34,197,94,.08)}.metric-icon{width:30px;height:30px;border-radius:12px;display:grid;place-items:center;background:#fff;color:#19a34a;font-size:1rem}.metric-card strong{font-size:1rem}.metric-card small{color:var(--muted)}
.tracker-form{display:grid;grid-template-columns:1fr auto;gap:12px;margin:16px 0}.bmi-card{padding:16px;display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;background:linear-gradient(135deg,#f4fdf7 0%,#f3fffb 100%)}.bmi-card strong{display:block;font-size:1.9rem;margin-top:4px}.bmi-note{color:#5e6b7b;font-size:.9rem;text-align:right}.mini-btn{width:auto}
@media (max-width:720px){.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.tracker-form,.bmi-card,.section-head{grid-template-columns:1fr;display:grid}.bmi-note{text-align:left}}
</style>
