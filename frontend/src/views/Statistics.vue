<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="fs-xl fw-bold">学习统计</h1>
      <button class="btn btn-outline btn-sm" @click="loadStatistics">
        刷新数据
      </button>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>

    <div v-else>
      <div class="mb-6" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px">
        <div class="stats-card">
          <div class="stats-number">{{ statistics.total_questions }}</div>
          <div class="stats-label">题库总数</div>
        </div>
        <div class="stats-card success">
          <div class="stats-number">{{ statistics.total_answers }}</div>
          <div class="stats-label">总答题数</div>
        </div>
        <div class="stats-card warning">
          <div class="stats-number">{{ statistics.accuracy }}%</div>
          <div class="stats-label">正确率</div>
        </div>
        <div class="stats-card danger">
          <div class="stats-number">{{ statistics.wrong_count }}</div>
          <div class="stats-label">错题数</div>
        </div>
      </div>

      <div class="card">
        <h2 class="fs-lg fw-bold mb-4">薄弱分类排行</h2>
        <p class="text-secondary mb-4">按分类错误率从高到低排序</p>
        
        <div v-if="statistics.weak_categories && statistics.weak_categories.length === 0" class="empty-state" style="padding: 40px 20px">
          <div class="empty-icon" style="font-size: 48px">📊</div>
          <div class="empty-text">暂无统计数据</div>
          <div class="empty-hint">开始答题后将显示分类统计</div>
        </div>

        <div v-else>
          <div
            v-for="(item, index) in statistics.weak_categories"
            :key="item.category"
            class="mb-4"
          >
            <div class="flex justify-between items-center mb-2">
              <div class="flex items-center gap-2">
                <span
                  class="badge"
                  :class="getRankBadgeClass(index)"
                >
                  第 {{ index + 1 }} 名
                </span>
                <span class="fw-bold">{{ item.category }}</span>
              </div>
              <div class="text-secondary text-sm">
                错误率：<span class="text-danger fw-bold">{{ item.error_rate }}%</span>
              </div>
            </div>
            <div class="progress-bar" style="height: 12px">
              <div
                class="progress-fill"
                :style="{
                  width: item.error_rate + '%',
                  background: getProgressColor(item.error_rate)
                }"
              ></div>
            </div>
            <div class="flex justify-between mt-1 text-sm text-secondary">
              <span>答题 {{ item.total_answers }} 次</span>
              <span>错误 {{ item.wrong_answers }} 次</span>
            </div>
          </div>
        </div>
      </div>

      <div v-if="statistics.total_answers > 0" class="card mt-6">
        <h2 class="fs-lg fw-bold mb-4">整体表现</h2>
        <div class="flex items-center gap-8">
          <div class="text-center" style="flex: 1">
            <div
              class="fs-2xl fw-bold mb-2"
              :class="statistics.accuracy >= 80 ? 'text-success' : statistics.accuracy >= 60 ? 'text-warning' : 'text-danger'"
            >
              {{ statistics.accuracy }}%
            </div>
            <div class="text-secondary">正确率</div>
          </div>
          <div style="flex: 2">
            <div class="progress-bar" style="height: 24px">
              <div
                class="progress-fill"
                :style="{
                  width: statistics.accuracy + '%',
                  background: getProgressColor(100 - statistics.accuracy)
                }"
              ></div>
            </div>
            <div class="flex justify-between mt-2 text-sm">
              <span class="text-success">正确：{{ statistics.total_answers - statistics.wrong_count }}</span>
              <span class="text-danger">错误：{{ statistics.wrong_count }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const loading = ref(false)
const statistics = ref({
  total_questions: 0,
  total_answers: 0,
  accuracy: 0,
  wrong_count: 0,
  weak_categories: []
})

const getRankBadgeClass = (index) => {
  const classes = ['badge-danger', 'badge-warning', 'badge-info']
  if (index < 3) {
    return classes[index]
  }
  return 'badge-secondary'
}

const getProgressColor = (percentage) => {
  if (percentage >= 70) {
    return 'linear-gradient(90deg, var(--danger-color), #f78989)'
  } else if (percentage >= 40) {
    return 'linear-gradient(90deg, var(--warning-color), #ebb563)'
  }
  return 'linear-gradient(90deg, var(--success-color), #85ce61)'
}

const loadStatistics = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/statistics')
    statistics.value = response.data
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStatistics()
})
</script>
