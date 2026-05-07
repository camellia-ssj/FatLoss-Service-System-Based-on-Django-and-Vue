<template>
  <AppShell>
    <div class="page-stack">
      <section class="hero-card glass-panel">
        <div class="hero-top">
          <div>
            <p class="eyebrow">Hi, {{ auth.user?.username || '训练者' }}</p>
            <h2>今天也继续燃脂</h2>
          </div>
          <div class="hero-checkin-state" :class="{ done: summary.checked_in_today, ready: summary.check_in_ready && !summary.checked_in_today }">
            <span>{{ summary.checked_in_today ? '今日已完成' : summary.check_in_ready ? '可立即打卡' : '尚未达标' }}</span>
          </div>
        </div>
        <div class="hero-stats">
          <div class="hero-stat"><span>连续</span><strong>{{ summary.current_streak ?? 0 }}</strong><em>天</em></div>
          <div class="hero-stat light"><span>累计打卡</span><strong>{{ summary.check_in_count ?? 0 }}</strong><em>次</em></div>
        </div>
      </section>

      <section class="focus-card glass-panel">
        <div class="section-head"><h3>今日重点</h3></div>
        <div class="focus-grid">
          <div class="focus-item main-goal">
            <span class="focus-label">当前目标</span>
            <template v-if="activeGoal">
              <strong>{{ activeGoal.target_weight }} kg</strong>
              <p class="muted">目标日期 {{ activeGoal.target_date }}</p>
              <p class="muted">剩余 {{ activeGoal.remaining }} kg</p>
              <p class="goal-status" :class="activeGoal.status">{{ goalStatusText }}</p>
            </template>
            <template v-else>
              <strong>还未设置</strong>
              <p class="muted">先添加你的阶段体重目标</p>
            </template>
          </div>
          <div class="focus-item quick-check">
            <div class="focus-row">
              <span class="focus-label">目标状态</span>
              <button class="link-inline" @click="router.push('/dashboard/goals')">目标明细</button>
            </div>
            <strong>{{ completedGoals.length }}/{{ goals.length || 0 }}</strong>
            <p class="muted">已完成目标</p>
            <p class="muted">上方目标不会像今日计划一样第二天清空</p>
          </div>
        </div>
      </section>

      <section class="memo-panel glass-panel">
        <div class="section-head"><h3>今日计划</h3></div>
        <div class="form-stack">
          <div class="memo-form">
            <input v-model="planForm.title" placeholder="例如：晚饭后快走 40 分钟" />
            <el-time-picker v-model="planForm.time" value-format="HH:mm" format="HH:mm" placeholder="选择时间" class="plan-time-picker" :editable="false" :clearable="false" />
          </div>
          <div class="form-separator" aria-hidden="true"></div>
          <div class="form-actions">
            <button class="primary-btn memo-submit" @click="addPlan">添加</button>
          </div>
        </div>
        <div v-if="plans.length" class="memo-list">
          <div class="memo-item" v-for="plan in plans.slice(0, 4)" :key="plan.id" :class="{ done: plan.completed }">
            <button class="check-btn" @click="togglePlan(plan)">{{ plan.completed ? '✓' : '' }}</button>
            <div class="memo-content"><strong>{{ plan.title }}</strong><span class="muted">{{ plan.time }}</span></div>
          </div>
        </div>
        <div v-else class="empty-state">还没有今日计划，先添加一条吧。</div>
      </section>

      <section class="checkin-panel glass-panel">
        <div class="checkin-head section-head">
          <div>
            <p class="checkin-kicker">每日达标打卡</p>
            <h3>饮水达标后，一键完成今日打卡</h3>
            <p class="muted">每次填写本次新增饮水量，例如先填 500，再填 300，系统会自动累计成 800</p>
          </div>
          <button class="checkin-cta" :class="{ disabled: !summary.check_in_ready || summary.checked_in_today, done: summary.checked_in_today }" @click="checkIn">
            {{ summary.checked_in_today ? '已打卡' : '立即打卡' }}
          </button>
        </div>
        <div class="checkin-grid">
          <div class="water-progress-card">
            <div class="progress-ring" :style="ringStyle"><div class="progress-ring-inner"><strong>{{ Math.round(summary.water_progress ?? 0) }}%</strong><span>饮水进度</span></div></div>
            <div class="water-copy">
              <strong>{{ summary.today_water ?? 0 }} / {{ summary.water_target ?? 2000 }} ml</strong>
              <p class="muted">{{ summary.checked_in_today ? '今天的燃脂打卡已经完成' : summary.check_in_ready ? '已达到健康饮水量，可以完成今日燃脂打卡' : `还差 ${summary.water_remaining ?? 0} ml 达标` }}</p>
            </div>
          </div>
          <div class="water-action-card">
            <div>
              <span class="focus-label">新增一次饮水</span>
              <p class="muted">输入本次刚喝下的水量，系统会自动累加到今天总量</p>
            </div>
            <div class="water-input-row">
              <input v-model="waterForm.amount" type="number" min="0" step="50" placeholder="例如 300 / 500" />
              <button class="ghost-btn" @click="saveWater">累计饮水</button>
            </div>
          </div>
        </div>
      </section>

      <section class="goal-panel glass-panel">
        <div class="section-head"><h3>新增减脂目标</h3></div>
        <div class="form-stack">
          <div class="goal-form">
            <input v-model="goalForm.current_weight" placeholder="当前体重 kg" />
            <input v-model="goalForm.target_weight" placeholder="目标体重 kg" />
            <el-date-picker v-model="goalForm.target_date" type="date" value-format="YYYY-MM-DD" format="YYYY-MM-DD" placeholder="请选择目标日期" class="goal-date-picker" :editable="false" :clearable="false" />
          </div>
          <div class="form-separator" aria-hidden="true"></div>
          <div class="form-actions">
            <button class="ghost-btn goal-submit" @click="saveGoal">保存目标</button>
          </div>
        </div>
      </section>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElDatePicker, ElTimePicker } from 'element-plus'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const auth = useAuthStore()
const toast = ref('')
const summary = ref({})
const goals = ref([])
const plans = ref([])
const today = new Date().toISOString().slice(0, 10)
const goalForm = reactive({ current_weight: '', target_weight: '', target_date: '' })
const planForm = reactive({ title: '', time: '20:00' })
const waterForm = reactive({ amount: '' })
const activeGoal = computed(() => goals.value.find((item) => item.status !== 'completed'))
const completedGoals = computed(() => goals.value.filter((item) => item.status === 'completed'))
const goalStatusText = computed(() => {
  if (!activeGoal.value) return ''
  if (activeGoal.value.status === 'completed') return '系统已根据最新体重判定目标完成'
  if (activeGoal.value.status === 'failed') return '目标日期已过，系统已判定未完成'
  return '系统会根据你最新录入的体重自动判定是否达成'
})
const ringStyle = computed(() => ({ background: `conic-gradient(#1db954 0% ${(summary.value.water_progress ?? 0)}%, rgba(255,255,255,.18) ${(summary.value.water_progress ?? 0)}% 100%)` }))
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }
const fetchSummary = async () => { summary.value = (await api.get('/api/core/summary/')).data; waterForm.amount = '' }
const fetchGoals = async () => { goals.value = (await api.get('/api/core/goals/')).data }
const fetchPlans = async () => { plans.value = (await api.get(`/api/core/plans/?date=${today}`)).data }
const addPlan = async () => {
  if (!planForm.title.trim()) return flash('请输入目标内容')
  await api.post('/api/core/plans/', { title: planForm.title, time: planForm.time || '20:00', completed: false, date: today })
  planForm.title = ''
  planForm.time = '20:00'
  flash('目标已添加')
  await fetchPlans()
}
const togglePlan = async (plan) => { await api.put(`/api/core/plans/${plan.id}/`, { completed: !plan.completed }); await fetchPlans() }
const saveGoal = async () => {
  if (!goalForm.current_weight || !goalForm.target_weight || !goalForm.target_date) return flash('请完整填写目标')
  await api.post('/api/core/goals/', {
    current_weight: Number(goalForm.current_weight),
    target_weight: Number(goalForm.target_weight),
    target_date: goalForm.target_date,
  })
  goalForm.current_weight = ''; goalForm.target_weight = ''; goalForm.target_date = ''
  flash('减脂目标已保存')
  await fetchGoals()
}
const saveWater = async () => {
  if (!waterForm.amount) return flash('请先填写本次饮水量')
  await api.post('/api/core/records/', { record_type: 'water', value: waterForm.amount, date: today, note: '饮水累加' })
  flash('已累计到今日饮水总量')
  await fetchSummary()
  await fetchGoals()
}
const checkIn = async () => {
  if (!summary.value.check_in_ready || summary.value.checked_in_today) return
  try { await api.post('/api/auth/check-in/'); flash('今日燃脂打卡成功'); await fetchSummary() }
  catch (error) { flash(error.response?.data?.message || '今天已经打卡') }
}
onMounted(async () => { await Promise.all([auth.fetchUser(), fetchSummary(), fetchGoals(), fetchPlans()]) })
</script>

<style scoped>
.hero-card,.focus-card,.memo-panel,.goal-panel,.checkin-panel{padding:18px;background:#fff}.hero-card{background:linear-gradient(180deg,#26cf67 0%,#1db954 100%);color:#fff;border:none;box-shadow:0 18px 32px rgba(34,197,94,.24)}
.hero-top,.hero-stats,.section-head,.focus-grid,.memo-item,.memo-content,.checkin-grid,.checkin-head,.water-input-row,.water-progress-card,.focus-row{display:flex;gap:12px}.hero-top,.section-head,.memo-item,.memo-content,.checkin-head,.water-input-row,.water-progress-card,.focus-row{justify-content:space-between;align-items:center}
.eyebrow{font-size:.85rem;opacity:.92;margin-bottom:6px}.hero-top h2,.section-head h3{margin:0}.hero-top h2{font-size:1.55rem}.hero-checkin-state{padding:10px 14px;border-radius:999px;background:rgba(255,255,255,.16);font-weight:700}.hero-checkin-state.ready{background:rgba(255,255,255,.24)}.hero-checkin-state.done{background:rgba(255,255,255,.28)}
.hero-stats{margin-top:18px}.hero-stat{flex:1;background:rgba(255,255,255,.18);border-radius:20px;padding:14px;display:grid;gap:2px}.hero-stat.light{background:rgba(255,255,255,.12)}.hero-stat span,.hero-stat em{font-style:normal;opacity:.86}.hero-stat strong{font-size:2rem;line-height:1.1}
.section-head{margin-bottom:14px}.section-head p,.checkin-kicker{margin:0}.focus-grid,.checkin-grid{align-items:stretch}.focus-item,.water-progress-card,.water-action-card{flex:1;padding:16px;border-radius:18px;background:#f8fafc;border:1px solid var(--line);display:grid;gap:8px}.focus-item strong,.water-copy strong{font-size:1.4rem}.focus-label,.checkin-kicker{color:var(--muted);font-size:.82rem}.checkin-kicker{letter-spacing:.12em;text-transform:uppercase;color:#6fb58b;margin-bottom:6px}.link-inline{border:none;background:transparent;color:#14914c;padding:0}.goal-status{margin:0;color:#14914c}.goal-status.failed{color:#d97706}
.checkin-cta{border:none;min-width:124px;padding:14px 18px;border-radius:16px;background:linear-gradient(135deg,#1db954,#159947);color:#fff;font-weight:700;box-shadow:0 16px 28px rgba(34,197,94,.16)}.checkin-cta.disabled{background:#d7dfe7;color:#7d8794;box-shadow:none}.checkin-cta.done{background:linear-gradient(135deg,#0ea5a1,#22c55e)}
.progress-ring{width:122px;height:122px;border-radius:50%;display:grid;place-items:center;padding:10px}.progress-ring-inner{width:100%;height:100%;border-radius:50%;background:#fff;display:grid;place-items:center;text-align:center}.progress-ring-inner strong{font-size:1.5rem;line-height:1}.progress-ring-inner span{color:var(--muted);font-size:.78rem}.water-copy{display:grid;gap:6px}.water-copy p{margin:0}
.form-stack,.memo-form,.goal-form{display:grid;gap:16px}.memo-form,.goal-form{grid-template-columns:1fr;padding:8px 2px 2px}.memo-form > *,.goal-form > *{width:100%;min-width:0}.form-separator{height:12px}.memo-panel .form-actions,.goal-panel .form-actions{display:block}.water-input-row{margin-top:8px}.memo-submit,.goal-submit{width:100%;margin-top:0;display:block;transform:none;position:relative;z-index:0}.memo-list{display:grid;gap:14px;margin-top:22px}.memo-item{padding:18px 16px;border-radius:18px;border:1px solid var(--line);background:#f8fafc}.memo-item.done{opacity:.72}.memo-item.done .memo-content strong{text-decoration:line-through}.check-btn{width:30px;height:30px;border-radius:50%;border:1px solid #d5dde8;background:#fff;color:var(--mint);font-weight:700;flex:0 0 30px}.memo-item.done .check-btn{background:#e9f8ee;border-color:#9fdfb4}.memo-content{flex:1}.memo-panel,.goal-panel{padding:24px 20px 20px}.memo-panel .section-head,.goal-panel .section-head{margin-bottom:18px}.memo-panel input,.goal-panel input{min-height:56px}.memo-panel .primary-btn,.goal-panel .ghost-btn{min-height:56px;border-radius:18px;box-shadow:none}.memo-panel :deep(.plan-time-picker),.goal-panel :deep(.goal-date-picker){margin-bottom:0}.memo-panel :deep(.plan-time-picker .el-input__wrapper),.goal-panel :deep(.goal-date-picker .el-input__wrapper){min-height:56px;border-radius:18px}.memo-panel .empty-state{margin-top:20px;padding:22px 18px;border-radius:22px;background:linear-gradient(180deg,#fbfcfe 0%,#f5f8fc 100%)}
:deep(.goal-date-picker),:deep(.plan-time-picker){width:100%!important;display:block!important;max-width:none}:deep(.goal-date-picker .el-input),:deep(.plan-time-picker .el-input){width:100%!important;display:block}:deep(.goal-date-picker .el-input__wrapper),:deep(.plan-time-picker .el-input__wrapper){width:100%;min-height:52px;border-radius:16px;box-shadow:none;background:#f8f9fc}:deep(.goal-date-picker .el-input__inner),:deep(.plan-time-picker .el-input__inner){width:100%}:deep(.goal-date-picker .el-input__wrapper.is-focus),:deep(.plan-time-picker .el-input__wrapper.is-focus){box-shadow:0 0 0 1px rgba(34,197,94,.4) inset;background:#fff}
@media (max-width:860px){.hero-top,.hero-stats,.focus-grid,.memo-content,.checkin-grid,.checkin-head,.water-input-row,.water-progress-card,.focus-row{flex-direction:column;align-items:stretch}.memo-form,.goal-form{grid-template-columns:1fr}.memo-panel,.goal-panel{padding:22px 18px 18px}.form-stack,.memo-form,.goal-form{gap:16px;padding:4px 0 0}.form-separator{height:12px}.memo-panel input,.goal-panel input{min-height:54px}.memo-panel .primary-btn,.goal-panel .ghost-btn{min-height:54px}.memo-submit,.goal-submit{margin-top:0}.memo-panel :deep(.plan-time-picker),.goal-panel :deep(.goal-date-picker){margin-bottom:0}.memo-panel :deep(.plan-time-picker .el-input__wrapper),.goal-panel :deep(.goal-date-picker .el-input__wrapper){min-height:54px}.memo-list{margin-top:18px}.memo-panel .empty-state{margin-top:18px}.checkin-cta{width:100%}}
</style>
