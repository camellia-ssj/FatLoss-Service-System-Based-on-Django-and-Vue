<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel list-shell">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div class="section-head">
          <div>
            <h2>目标明细</h2>
            <p class="muted">查看已完成和未完成目标，支持删除</p>
          </div>
        </div>

        <section class="goal-section">
          <div class="goal-title-row">
            <h3>未完成目标</h3>
            <span class="muted">{{ pendingGoals.length }} 个</span>
          </div>
          <div class="goal-list" v-if="pendingGoals.length">
            <div class="goal-card" v-for="goal in pendingGoals" :key="goal.id">
              <div>
                <strong>目标 {{ goal.target_weight }} kg</strong>
                <p class="muted">目标日期 {{ goal.target_date }}</p>
                <p class="muted">当前起始 {{ goal.current_weight }} kg · 剩余 {{ goal.remaining }} kg</p>
              </div>
              <button class="delete-btn" @click="removeGoal(goal.id)">删除</button>
            </div>
          </div>
          <div v-else class="empty-state">暂无未完成目标</div>
        </section>

        <section class="goal-section">
          <div class="goal-title-row">
            <h3>已完成目标</h3>
            <span class="muted">{{ completedGoals.length }} 个</span>
          </div>
          <div class="goal-list" v-if="completedGoals.length">
            <div class="goal-card done" v-for="goal in completedGoals" :key="goal.id">
              <div>
                <strong>目标 {{ goal.target_weight }} kg</strong>
                <p class="muted">完成日期 {{ goal.end_date || goal.target_date }}</p>
                <p class="muted">最终体重 {{ goal.final_weight || '--' }} kg</p>
              </div>
              <button class="delete-btn" @click="removeGoal(goal.id)">删除</button>
            </div>
          </div>
          <div v-else class="empty-state">暂无已完成目标</div>
        </section>
      </section>
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'

const router = useRouter()
const goals = ref([])
const completedGoals = computed(() => goals.value.filter((item) => item.status === 'completed'))
const pendingGoals = computed(() => goals.value.filter((item) => item.status !== 'completed'))
const fetchGoals = async () => { goals.value = (await api.get('/api/core/goals/')).data }
const removeGoal = async (id) => { await api.delete(`/api/core/goals/${id}/`); await fetchGoals() }
onMounted(fetchGoals)
</script>

<style scoped>
.list-shell{padding:16px;background:#fff}.nav-back{border:none;background:transparent;display:inline-flex;align-items:center;gap:4px;color:#2f3b4b;padding:0}.nav-back span{font-size:1.6rem;line-height:1}.nav-back em{font-style:normal;font-size:.92rem}.section-head h2,.section-head p,.goal-title-row h3{margin:0}.goal-section{margin-top:18px}.goal-title-row{display:flex;justify-content:space-between;align-items:center;gap:12px}.goal-list{display:grid;gap:12px;margin-top:12px}.goal-card{padding:14px;border-radius:16px;background:#f8fafc;border:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:12px}.goal-card.done{opacity:.82}.goal-actions{display:flex;gap:10px;flex-wrap:wrap}.delete-btn{border:none;background:#ffe8e8;color:#d93025;border-radius:999px;padding:8px 14px}
@media (max-width:720px){.goal-card{flex-direction:column;align-items:stretch}}
</style>
