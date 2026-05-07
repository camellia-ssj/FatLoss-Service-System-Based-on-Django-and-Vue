<template>
  <div class="chart-card glass-panel">
    <div class="chart-head">
      <div>
        <h3>{{ title }}</h3>
      </div>
      <span class="muted">最近 {{ points.length || 0 }} 条</span>
    </div>

    <div v-if="!points.length" class="empty-state">还没有记录，先添加一条数据吧。</div>

    <div v-else class="chart-wrap">
      <svg viewBox="0 0 320 180" class="chart-svg" preserveAspectRatio="none">
        <defs>
          <linearGradient id="line-gradient" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0%" stop-color="#7adf9a" />
            <stop offset="100%" stop-color="#1db954" />
          </linearGradient>
          <linearGradient id="fill-gradient" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stop-color="rgba(34,197,94,0.22)" />
            <stop offset="100%" stop-color="rgba(34,197,94,0.02)" />
          </linearGradient>
          <linearGradient id="secondary-line-gradient" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0%" stop-color="#4db8ff" />
            <stop offset="100%" stop-color="#5b6cff" />
          </linearGradient>
        </defs>

        <path :d="areaPath" fill="url(#fill-gradient)" />
        <path :d="linePath" fill="none" stroke="url(#line-gradient)" stroke-width="4" stroke-linecap="round" />
        <path v-if="secondaryLinePath" :d="secondaryLinePath" fill="none" stroke="url(#secondary-line-gradient)" stroke-width="3" stroke-linecap="round" stroke-dasharray="8 6" />

        <g v-for="point in normalized" :key="point.label">
          <circle :cx="point.x" :cy="point.y" r="4.5" fill="#ffffff" stroke="#20c05c" stroke-width="2" />
        </g>

        <g v-for="point in normalizedSecondary" :key="point.label + '-secondary'">
          <circle :cx="point.x" :cy="point.y" r="3.5" fill="#ffffff" stroke="#4d7cff" stroke-width="2" />
        </g>
      </svg>

      <div class="chart-legend" v-if="secondaryPoints.length">
        <span><i class="legend-dot primary"></i>{{ primaryLegend }}</span>
        <span><i class="legend-dot secondary"></i>{{ secondaryLegend }}</span>
      </div>

      <div class="labels">
        <div v-for="point in normalized" :key="point.label + '-label'" class="label-item">
          <span>{{ point.label }}</span>
          <strong>{{ point.value }}</strong>
          <em v-if="secondaryLookup[point.label]">BMI {{ secondaryLookup[point.label] }}</em>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: {
    type: String,
    default: '体态变化'
  },
  points: {
    type: Array,
    default: () => []
  },
  secondaryPoints: {
    type: Array,
    default: () => []
  },
  primaryLegend: {
    type: String,
    default: '主趋势'
  },
  secondaryLegend: {
    type: String,
    default: 'BMI趋势'
  }
})

const normalize = (inputPoints) => {
  if (!inputPoints.length) return []
  const values = inputPoints.map((item) => Number(item.value))
  const min = Math.min(...values)
  const max = Math.max(...values)
  const spread = max - min || 1

  return inputPoints.map((item, index) => {
    const x = inputPoints.length === 1 ? 160 : 20 + (280 / (inputPoints.length - 1)) * index
    const y = 140 - ((Number(item.value) - min) / spread) * 100
    return {
      ...item,
      x,
      y,
      value: Number(item.value).toFixed(1)
    }
  })
}

const normalized = computed(() => normalize(props.points))
const normalizedSecondary = computed(() => normalize(props.secondaryPoints))
const secondaryLookup = computed(() => Object.fromEntries(normalizedSecondary.value.map((item) => [item.label, item.value])))

const linePath = computed(() => {
  if (!normalized.value.length) return ''
  return normalized.value.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ')
})

const secondaryLinePath = computed(() => {
  if (!normalizedSecondary.value.length) return ''
  return normalizedSecondary.value.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ')
})

const areaPath = computed(() => {
  if (!normalized.value.length) return ''
  const first = normalized.value[0]
  const last = normalized.value[normalized.value.length - 1]
  return `${linePath.value} L ${last.x} 160 L ${first.x} 160 Z`
})
</script>

<style scoped>
.chart-card {
  padding: 18px;
}

.chart-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  margin-bottom: 12px;
}

h3 {
  margin: 0;
  font-size: 1rem;
}

.chart-wrap {
  display: grid;
  gap: 12px;
}

.chart-svg {
  width: 100%;
  height: 200px;
}

.chart-legend {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  color: var(--muted);
  font-size: 0.82rem;
}

.chart-legend span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  display: inline-block;
}

.legend-dot.primary {
  background: #1db954;
}

.legend-dot.secondary {
  background: #5b6cff;
}

.labels {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(72px, 1fr));
  gap: 8px;
}

.label-item {
  background: #f7f9fc;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 10px;
  text-align: center;
}

.label-item span {
  display: block;
  color: var(--muted);
  font-size: 0.76rem;
  margin-bottom: 6px;
}

.label-item em {
  display: block;
  margin-top: 6px;
  font-style: normal;
  font-size: 0.74rem;
  color: #5b6cff;
}
</style>
