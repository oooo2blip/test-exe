<template>
  <div>
    <div class="mb-6">
      <div class="flex justify-between items-center mb-4">
        <h1 class="fs-xl fw-bold">错题本</h1>
        <div class="text-secondary">
          共 {{ wrongAnswers.length }} 道错题
        </div>
      </div>
      
      <div class="flex gap-2">
        <button
          class="btn"
          :class="activeTab === 'all' ? 'btn-primary' : 'btn-outline'"
          @click="switchTab('all')"
        >
          全部错题
        </button>
        <button
          class="btn"
          :class="activeTab === 'review' ? 'btn-primary' : 'btn-outline'"
          @click="switchTab('review')"
        >
          待复习
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>

    <div v-else-if="wrongAnswers.length === 0" class="empty-state">
      <div class="empty-icon">🎉</div>
      <div class="empty-text">{{ activeTab === 'review' ? '暂无待复习的错题' : '太棒了！暂无错题' }}</div>
      <div class="empty-hint">{{ activeTab === 'review' ? '继续保持，或者切换到全部错题查看' : '继续保持，加油！' }}</div>
    </div>

    <div v-else>
      <div
        v-for="(wrongAnswer, index) in wrongAnswers"
        :key="wrongAnswer.id"
        class="card"
      >
        <div class="flex justify-between items-start mb-4">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="badge badge-danger">错题 #{{ index + 1 }}</span>
            <span :class="getTypeBadgeClass(wrongAnswer.type)">
              {{ getTypeLabel(wrongAnswer.type) }}
            </span>
            <span v-if="wrongAnswer.category" class="badge badge-info">
              {{ wrongAnswer.category }}
            </span>
            <span :class="getReviewStatusBadgeClass(wrongAnswer)">
              {{ getReviewStatusText(wrongAnswer) }}
            </span>
          </div>
          <button
            class="btn btn-danger btn-sm"
            @click="confirmRemove(wrongAnswer.id)"
          >
            移除
          </button>
        </div>

        <div class="mb-4">
          <p class="fs-lg" style="line-height: 1.8">{{ wrongAnswer.content }}</p>
        </div>

        <template v-if="!isRetrying(wrongAnswer.id)">
          <div v-if="wrongAnswer.options && wrongAnswer.options.length > 0" class="mb-4">
            <div
              v-for="(option, optIndex) in wrongAnswer.options"
              :key="optIndex"
              class="option-card"
              :class="getOptionClass(wrongAnswer, optIndex)"
              style="cursor: default"
            >
              <div class="flex items-center">
                <span class="option-label">{{ String.fromCharCode(65 + optIndex) }}</span>
                <span>{{ option }}</span>
              </div>
            </div>
          </div>

          <div class="mb-4">
            <span class="text-secondary">你的答案：</span>
            <span class="text-danger fw-bold">{{ formatUserAnswer(wrongAnswer) }}</span>
            <span class="mx-2">|</span>
            <span class="text-secondary">正确答案：</span>
            <span class="text-success fw-bold">{{ formatCorrectAnswer(wrongAnswer) }}</span>
          </div>

          <div v-if="wrongAnswer.explanation" class="mb-4">
            <span class="fw-bold">解析：</span>
            <span class="text-secondary">{{ wrongAnswer.explanation }}</span>
          </div>

          <div v-if="wrongAnswer.streak !== undefined" class="mb-4 text-secondary text-sm">
            <span>连续正确: {{ wrongAnswer.streak }} 次</span>
            <span v-if="wrongAnswer.next_review_at" class="ml-4">下次复习: {{ formatNextReview(wrongAnswer.next_review_at) }}</span>
          </div>

          <div class="text-center">
            <button
              class="btn btn-primary"
              @click="startRetry(wrongAnswer)"
              :disabled="!isReadyForReview(wrongAnswer)"
            >
              重新作答
            </button>
            <span v-if="!isReadyForReview(wrongAnswer)" class="ml-2 text-secondary text-sm">
              复习时间未到
            </span>
          </div>
        </template>

        <template v-else>
          <template v-if="wrongAnswer.type === 'single'">
            <div class="mb-4">
              <div
                v-for="(option, optIndex) in wrongAnswer.options"
                :key="optIndex"
                class="option-card"
                :class="{
                  selected: retrySelectedAnswer === String(optIndex),
                  correct: retrySubmitted && getCorrectIndices(wrongAnswer).includes(optIndex),
                  wrong: retrySubmitted && retrySelectedAnswer === String(optIndex) && !getCorrectIndices(wrongAnswer).includes(optIndex)
                }"
                :style="{ cursor: retrySubmitted ? 'default' : 'pointer' }"
                @click="!retrySubmitted && selectRetrySingle(optIndex, wrongAnswer)"
              >
                <div class="flex items-center">
                  <span class="option-label">{{ String.fromCharCode(65 + optIndex) }}</span>
                  <span>{{ option }}</span>
                </div>
              </div>
            </div>
          </template>

          <template v-else-if="wrongAnswer.type === 'multiple'">
            <div class="mb-4">
              <div
                v-for="(option, optIndex) in wrongAnswer.options"
                :key="optIndex"
                class="option-card"
                :class="{
                  selected: retrySelectedAnswers.includes(String(optIndex)),
                  correct: retrySubmitted && getCorrectIndices(wrongAnswer).includes(optIndex),
                  wrong: retrySubmitted && retrySelectedAnswers.includes(String(optIndex)) && !getCorrectIndices(wrongAnswer).includes(optIndex)
                }"
                :style="{ cursor: retrySubmitted ? 'default' : 'pointer' }"
                @click="!retrySubmitted && toggleRetryMultiple(optIndex)"
              >
                <div class="flex items-center">
                  <span class="option-label">{{ String.fromCharCode(65 + optIndex) }}</span>
                  <span>{{ option }}</span>
                </div>
              </div>
            </div>
            <div v-if="!retrySubmitted" class="text-center mb-4">
              <button
                class="btn btn-primary"
                @click="submitRetryMultiple(wrongAnswer)"
                :disabled="retrySelectedAnswers.length === 0"
              >
                确定提交
              </button>
            </div>
          </template>

          <template v-else-if="wrongAnswer.type === 'judge'">
            <div class="mb-4">
              <div class="flex gap-4">
                <div
                  class="option-card flex-1 text-center"
                  :class="{
                    selected: retrySelectedAnswer === 'true',
                    correct: retrySubmitted && wrongAnswer.answer === 'true',
                    wrong: retrySubmitted && retrySelectedAnswer === 'true' && wrongAnswer.answer !== 'true'
                  }"
                  :style="{ cursor: retrySubmitted ? 'default' : 'pointer' }"
                  @click="!retrySubmitted && selectRetryJudge('true', wrongAnswer)"
                >
                  <span class="fs-xl">✓</span>
                  <div class="mt-2">正确</div>
                </div>
                <div
                  class="option-card flex-1 text-center"
                  :class="{
                    selected: retrySelectedAnswer === 'false',
                    correct: retrySubmitted && wrongAnswer.answer === 'false',
                    wrong: retrySubmitted && retrySelectedAnswer === 'false' && wrongAnswer.answer !== 'false'
                  }"
                  :style="{ cursor: retrySubmitted ? 'default' : 'pointer' }"
                  @click="!retrySubmitted && selectRetryJudge('false', wrongAnswer)"
                >
                  <span class="fs-xl">✗</span>
                  <div class="mt-2">错误</div>
                </div>
              </div>
            </div>
          </template>

          <template v-else-if="wrongAnswer.type === 'fill'">
            <div class="mb-4">
              <textarea
                v-model="retryFillAnswer"
                class="input textarea"
                placeholder="请输入你的答案..."
                :disabled="retrySubmitted"
              ></textarea>
              <div v-if="!retrySubmitted" class="text-center mt-4">
                <button
                  class="btn btn-primary"
                  @click="submitRetryFill(wrongAnswer)"
                  :disabled="!retryFillAnswer.trim()"
                >
                  提交答案
                </button>
              </div>
            </div>
          </template>

          <template v-if="retrySubmitted">
            <div
              class="card mb-4"
              :style="{
                borderLeft: retryIsCorrect ? '4px solid var(--success-color)' : '4px solid var(--danger-color)'
              }"
            >
              <div class="flex items-center mb-2">
                <span class="result-icon" :class="retryIsCorrect ? 'success' : 'error'">
                  {{ retryIsCorrect ? '✓' : '✗' }}
                </span>
                <span class="fs-lg fw-bold" :class="retryIsCorrect ? 'text-success' : 'text-danger'">
                  {{ retryResultMessage }}
                </span>
              </div>
              <div class="text-secondary mb-2">
                {{ retryDetailMessage }}
              </div>
              <div v-if="wrongAnswer.explanation">
                <span class="fw-bold">解析：</span>
                <span class="text-secondary">{{ wrongAnswer.explanation }}</span>
              </div>
            </div>
            
            <div class="text-center">
              <button
                class="btn btn-default"
                @click="cancelRetry"
              >
                返回列表
              </button>
            </div>
          </template>

          <div v-else class="text-center">
            <button
              class="btn btn-default"
              @click="cancelRetry"
            >
              取消
            </button>
          </div>
        </template>
      </div>
    </div>

    <div v-if="showRemoveConfirm" class="modal-overlay" @click.self="showRemoveConfirm = false">
      <div class="modal" style="max-width: 400px">
        <div class="modal-body text-center">
          <div class="text-warning fs-2xl mb-4">⚠️</div>
          <h3 class="fs-lg fw-bold mb-2">确认移除</h3>
          <p class="text-secondary mb-6">确定要从错题本中移除此题吗？</p>
          <div class="flex gap-3 justify-center">
            <button class="btn btn-default" @click="showRemoveConfirm = false">取消</button>
            <button class="btn btn-danger" @click="removeWrongAnswer">确认移除</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const wrongAnswers = ref([])
const loading = ref(false)
const showRemoveConfirm = ref(false)
const removeTargetId = ref(null)
const activeTab = ref('all')

const retryWrongAnswerId = ref(null)
const retrySelectedAnswer = ref('')
const retrySelectedAnswers = ref([])
const retryFillAnswer = ref('')
const retrySubmitted = ref(false)
const retryIsCorrect = ref(false)
const retryResultMessage = ref('')
const retryDetailMessage = ref('')

const getTypeLabel = (type) => {
  const labels = {
    single: '单选',
    multiple: '多选',
    judge: '判断',
    fill: '填空'
  }
  return labels[type] || type
}

const getTypeBadgeClass = (type) => {
  const classes = {
    single: 'badge badge-primary',
    multiple: 'badge badge-warning',
    judge: 'badge badge-info',
    fill: 'badge badge-success'
  }
  return classes[type] || 'badge badge-info'
}

const getReviewStatusBadgeClass = (wrongAnswer) => {
  if (isReadyForReview(wrongAnswer)) {
    return 'badge badge-danger'
  }
  return 'badge badge-secondary'
}

const getReviewStatusText = (wrongAnswer) => {
  if (isReadyForReview(wrongAnswer)) {
    return '待复习'
  }
  return '复习中'
}

const isReadyForReview = (wrongAnswer) => {
  if (!wrongAnswer.next_review_at) return true
  const now = new Date()
  const reviewTime = new Date(wrongAnswer.next_review_at)
  return now >= reviewTime
}

const formatNextReview = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return dateStr
  
  const now = new Date()
  const diffMs = date - now
  
  if (diffMs <= 0) {
    return '已到期'
  }
  
  const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24))
  const diffHours = Math.ceil(diffMs / (1000 * 60 * 60))
  
  if (diffHours < 1) {
    return '即将到期'
  } else if (diffHours < 24) {
    return `${diffHours}小时后`
  } else {
    return `${diffDays}天后`
  }
}

const getCorrectIndices = (wrongAnswer) => {
  return wrongAnswer.answer.split(',').map(Number)
}

const getOptionClass = (wrongAnswer, index) => {
  const correctIndices = getCorrectIndices(wrongAnswer)
  const userIndices = wrongAnswer.user_answer.split(',').map(Number)
  
  if (correctIndices.includes(index) && userIndices.includes(index)) {
    return 'correct'
  } else if (correctIndices.includes(index)) {
    return 'correct'
  } else if (userIndices.includes(index)) {
    return 'wrong'
  }
  return ''
}

const formatUserAnswer = (wrongAnswer) => {
  if (wrongAnswer.type === 'judge') {
    return wrongAnswer.user_answer === 'true' ? '正确' : '错误'
  }
  if (wrongAnswer.type === 'single' || wrongAnswer.type === 'multiple') {
    const indices = wrongAnswer.user_answer.split(',').map(Number)
    return indices.map(i => String.fromCharCode(65 + i)).join('、')
  }
  return wrongAnswer.user_answer
}

const formatCorrectAnswer = (wrongAnswer) => {
  if (wrongAnswer.type === 'judge') {
    return wrongAnswer.answer === 'true' ? '正确' : '错误'
  }
  if (wrongAnswer.type === 'single' || wrongAnswer.type === 'multiple') {
    const indices = wrongAnswer.answer.split(',').map(Number)
    return indices.map(i => String.fromCharCode(65 + i)).join('、')
  }
  return wrongAnswer.answer
}

const loadWrongAnswers = async () => {
  loading.value = true
  try {
    const url = activeTab.value === 'review' 
      ? '/api/wrong-answers/review' 
      : '/api/wrong-answers'
    const response = await axios.get(url)
    wrongAnswers.value = response.data
  } catch (error) {
    console.error('加载错题本失败:', error)
  } finally {
    loading.value = false
  }
}

const switchTab = (tab) => {
  activeTab.value = tab
  loadWrongAnswers()
}

const confirmRemove = (id) => {
  removeTargetId.value = id
  showRemoveConfirm.value = true
}

const removeWrongAnswer = async () => {
  try {
    await axios.delete(`/api/wrong-answers/${removeTargetId.value}`)
    showRemoveConfirm.value = false
    await loadWrongAnswers()
  } catch (error) {
    console.error('移除错题失败:', error)
    alert('移除失败，请重试')
  }
}

const isRetrying = (id) => {
  return retryWrongAnswerId.value === id
}

const startRetry = (wrongAnswer) => {
  retryWrongAnswerId.value = wrongAnswer.id
  retrySelectedAnswer.value = ''
  retrySelectedAnswers.value = []
  retryFillAnswer.value = ''
  retrySubmitted.value = false
  retryIsCorrect.value = false
  retryResultMessage.value = ''
  retryDetailMessage.value = ''
}

const cancelRetry = () => {
  retryWrongAnswerId.value = null
  loadWrongAnswers()
}

const selectRetrySingle = async (index, wrongAnswer) => {
  retrySelectedAnswer.value = String(index)
  await submitRetry(wrongAnswer)
}

const toggleRetryMultiple = (index) => {
  const idx = String(index)
  const pos = retrySelectedAnswers.value.indexOf(idx)
  if (pos > -1) {
    retrySelectedAnswers.value.splice(pos, 1)
  } else {
    retrySelectedAnswers.value.push(idx)
  }
  retrySelectedAnswers.value.sort((a, b) => Number(a) - Number(b))
}

const submitRetryMultiple = async (wrongAnswer) => {
  retrySelectedAnswer.value = retrySelectedAnswers.value.join(',')
  await submitRetry(wrongAnswer)
}

const selectRetryJudge = async (answer, wrongAnswer) => {
  retrySelectedAnswer.value = answer
  await submitRetry(wrongAnswer)
}

const submitRetryFill = async (wrongAnswer) => {
  retrySelectedAnswer.value = retryFillAnswer.value.trim()
  await submitRetry(wrongAnswer)
}

const submitRetry = async (wrongAnswer) => {
  try {
    const response = await axios.post('/api/wrong-answers/retry', {
      wrong_answer_id: wrongAnswer.id,
      user_answer: retrySelectedAnswer.value
    })
    
    retrySubmitted.value = true
    retryIsCorrect.value = response.data.is_correct
    
    if (response.data.is_correct) {
      if (response.data.removed) {
        retryResultMessage.value = '回答正确！已从错题本移除'
        retryDetailMessage.value = `连续正确${response.data.streak}次，已掌握这道题`
      } else {
        retryResultMessage.value = '回答正确！'
        retryDetailMessage.value = `连续正确${response.data.streak}次，${response.data.days_until_next_review}天后再来复习`
      }
    } else {
      retryResultMessage.value = '回答错误'
      retryDetailMessage.value = response.data.message || '请继续练习'
    }
  } catch (error) {
    console.error('提交重试答案失败:', error)
    alert('提交失败，请重试')
  }
}

onMounted(() => {
  loadWrongAnswers()
})
</script>