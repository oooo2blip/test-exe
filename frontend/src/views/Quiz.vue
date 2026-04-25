<template>
  <div>
    <template v-if="!isStarted">
      <div class="card">
        <h1 class="fs-xl fw-bold mb-6 text-center">开始答题</h1>
        
        <div class="form-group">
          <label class="form-label">练习模式</label>
          <div class="flex gap-4">
            <label class="flex items-center gap-2 cursor-pointer">
              <input type="radio" v-model="quizConfig.mode" value="sequential" />
              <span>顺序练习</span>
            </label>
            <label class="flex items-center gap-2 cursor-pointer">
              <input type="radio" v-model="quizConfig.mode" value="random" />
              <span>随机练习</span>
            </label>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">题目数量</label>
          <input
            v-model.number="quizConfig.count"
            type="number"
            class="input"
            min="1"
            :max="totalQuestions || 100"
            style="width: 200px"
          />
          <div class="form-hint">题库共有 {{ totalQuestions }} 道题目</div>
        </div>

        <div class="form-group">
          <label class="form-label">分类筛选（可选）</label>
          <select v-model="quizConfig.category" class="input select" style="width: 200px">
            <option value="">全部分类</option>
            <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
          </select>
        </div>

        <div class="text-center mt-6">
          <button
            class="btn btn-primary btn-lg"
            @click="startQuiz"
            :disabled="totalQuestions === 0"
          >
            开始答题
          </button>
          <div v-if="totalQuestions === 0" class="text-secondary mt-2">
            题库为空，请先添加题目
          </div>
        </div>
      </div>
    </template>

    <template v-else-if="!isFinished">
      <div class="card">
        <div class="flex justify-between items-center mb-6">
          <div class="fs-lg fw-bold">
            第 {{ currentIndex + 1 }} / {{ totalQuestionsInQuiz }} 题
          </div>
          <button
            class="btn btn-outline btn-sm"
            @click="toggleFavorite"
          >
            <span>{{ currentQuestion.is_favorite ? '⭐' : '☆' }}</span>
            <span>{{ currentQuestion.is_favorite ? '已收藏' : '收藏' }}</span>
          </button>
        </div>

        <div class="progress-bar mb-6">
          <div
            class="progress-fill"
            :style="{ width: ((currentIndex + 1) / totalQuestionsInQuiz) * 100 + '%' }"
          ></div>
        </div>

        <div class="mb-4">
          <span :class="getTypeBadgeClass(currentQuestion.type)">
            {{ getTypeLabel(currentQuestion.type) }}
          </span>
          <span v-if="currentQuestion.category" class="badge badge-info" style="margin-left: 8px">
            {{ currentQuestion.category }}
          </span>
        </div>

        <div class="mb-6">
          <p class="fs-lg" style="line-height: 1.8">{{ currentQuestion.content }}</p>
        </div>

        <template v-if="currentQuestion.type === 'single'">
          <div class="mb-6">
            <div
              v-for="(option, index) in currentQuestion.options"
              :key="index"
              class="option-card"
              :class="{
                selected: selectedAnswer === String(index),
                correct: isSubmitted && correctIndices.includes(index),
                wrong: isSubmitted && selectedAnswer === String(index) && !correctIndices.includes(index)
              }"
              :style="{ cursor: isSubmitted ? 'default' : 'pointer' }"
              @click="!isSubmitted && selectSingleAnswer(index)"
            >
              <div class="flex items-center">
                <span class="option-label">{{ String.fromCharCode(65 + index) }}</span>
                <span>{{ option }}</span>
              </div>
            </div>
          </div>
        </template>

        <template v-else-if="currentQuestion.type === 'multiple'">
          <div class="mb-6">
            <div
              v-for="(option, index) in currentQuestion.options"
              :key="index"
              class="option-card"
              :class="{
                selected: selectedAnswers.includes(String(index)),
                correct: isSubmitted && correctIndices.includes(index),
                wrong: isSubmitted && selectedAnswers.includes(String(index)) && !correctIndices.includes(index)
              }"
              :style="{ cursor: isSubmitted ? 'default' : 'pointer' }"
              @click="!isSubmitted && toggleMultipleAnswer(index)"
            >
              <div class="flex items-center">
                <span class="option-label">{{ String.fromCharCode(65 + index) }}</span>
                <span>{{ option }}</span>
              </div>
            </div>
          </div>
          <div v-if="!isSubmitted" class="text-center mb-6">
            <button
              class="btn btn-primary"
              @click="submitMultipleAnswer"
              :disabled="selectedAnswers.length === 0"
            >
              确定提交
            </button>
          </div>
        </template>

        <template v-else-if="currentQuestion.type === 'judge'">
          <div class="mb-6">
            <div class="flex gap-4">
              <div
                class="option-card flex-1 text-center"
                :class="{
                  selected: selectedAnswer === 'true',
                  correct: isSubmitted && currentQuestion.answer === 'true',
                  wrong: isSubmitted && selectedAnswer === 'true' && currentQuestion.answer !== 'true'
                }"
                :style="{ cursor: isSubmitted ? 'default' : 'pointer' }"
                @click="!isSubmitted && selectJudgeAnswer('true')"
              >
                <span class="fs-xl">✓</span>
                <div class="mt-2">正确</div>
              </div>
              <div
                class="option-card flex-1 text-center"
                :class="{
                  selected: selectedAnswer === 'false',
                  correct: isSubmitted && currentQuestion.answer === 'false',
                  wrong: isSubmitted && selectedAnswer === 'false' && currentQuestion.answer !== 'false'
                }"
                :style="{ cursor: isSubmitted ? 'default' : 'pointer' }"
                @click="!isSubmitted && selectJudgeAnswer('false')"
              >
                <span class="fs-xl">✗</span>
                <div class="mt-2">错误</div>
              </div>
            </div>
          </div>
        </template>

        <template v-else-if="currentQuestion.type === 'fill'">
          <div class="mb-6">
            <textarea
              v-model="fillAnswer"
              class="input textarea"
              placeholder="请输入你的答案..."
              :disabled="isSubmitted"
            ></textarea>
            <div v-if="!isSubmitted" class="text-center mt-4">
              <button
                class="btn btn-primary"
                @click="submitFillAnswer"
                :disabled="!fillAnswer.trim()"
              >
                提交答案
              </button>
            </div>
          </div>
        </template>

        <template v-if="isSubmitted">
          <div
            class="card mb-6"
            :style="{
              borderLeft: isCorrect ? '4px solid var(--success-color)' : '4px solid var(--danger-color)'
            }"
          >
            <div class="flex items-center mb-4">
              <span class="result-icon" :class="isCorrect ? 'success' : 'error'">
                {{ isCorrect ? '✓' : '✗' }}
              </span>
              <span class="fs-lg fw-bold" :class="isCorrect ? 'text-success' : 'text-danger'">
                {{ isCorrect ? '回答正确！' : '回答错误' }}
              </span>
            </div>
            <div class="mb-4">
              <span class="fw-bold">正确答案：</span>
              <span class="text-success">{{ formatAnswer(currentQuestion) }}</span>
            </div>
            <div v-if="currentQuestion.explanation">
              <span class="fw-bold">解析：</span>
              <span class="text-secondary">{{ currentQuestion.explanation }}</span>
            </div>
          </div>
        </template>

        <div class="flex justify-between items-center mt-6">
          <button
            class="btn btn-default"
            @click="prevQuestion"
            :disabled="currentIndex === 0"
          >
            上一题
          </button>
          <button
            v-if="currentIndex === totalQuestionsInQuiz - 1 && isSubmitted"
            class="btn btn-primary"
            @click="finishQuiz"
          >
            完成答题
          </button>
          <button
            v-else-if="isSubmitted"
            class="btn btn-primary"
            @click="nextQuestion"
          >
            下一题
          </button>
          <button
            v-else
            class="btn btn-default"
            disabled
          >
            请先提交答案
          </button>
        </div>
      </div>
    </template>

    <template v-else>
      <div class="card text-center">
        <h1 class="fs-2xl fw-bold mb-6">答题完成！</h1>
        
        <div class="mb-8">
          <div class="fs-2xl fw-bold mb-2">
            <span :class="accuracy >= 60 ? 'text-success' : 'text-danger'">
              {{ accuracy }}%
            </span>
          </div>
          <div class="text-secondary">正确率</div>
        </div>

        <div class="flex justify-center gap-8 mb-8">
          <div>
            <div class="fs-xl fw-bold text-success">{{ correctCount }}</div>
            <div class="text-secondary">答对</div>
          </div>
          <div>
            <div class="fs-xl fw-bold text-danger">{{ wrongCount }}</div>
            <div class="text-secondary">答错</div>
          </div>
          <div>
            <div class="fs-xl fw-bold">{{ totalQuestionsInQuiz }}</div>
            <div class="text-secondary">总题数</div>
          </div>
        </div>

        <div v-if="wrongCount > 0" class="mb-6">
          <router-link to="/wrong" class="btn btn-warning">
            查看错题本
          </router-link>
        </div>

        <div class="flex justify-center gap-4">
          <button class="btn btn-primary" @click="restartQuiz">
            再练一组
          </button>
          <router-link to="/bank" class="btn btn-default">
            返回题库
          </router-link>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const categories = ref([])
const totalQuestions = ref(0)

const quizConfig = ref({
  mode: 'sequential',
  count: 20,
  category: ''
})

const isStarted = ref(false)
const isFinished = ref(false)

const questionIds = ref([])
const totalQuestionsInQuiz = ref(0)
const currentIndex = ref(0)
const currentQuestion = ref({})

const selectedAnswer = ref('')
const selectedAnswers = ref([])
const fillAnswer = ref('')
const isSubmitted = ref(false)
const isCorrect = ref(false)
const correctIndices = ref([])

const correctCount = ref(0)
const wrongCount = ref(0)
const answerResults = ref([])

const accuracy = computed(() => {
  if (totalQuestionsInQuiz.value === 0) return 0
  return Math.round((correctCount.value / totalQuestionsInQuiz.value) * 100)
})

const getTypeLabel = (type) => {
  const labels = {
    single: '单选题',
    multiple: '多选题',
    judge: '判断题',
    fill: '填空题'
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

const formatAnswer = (question) => {
  if (question.type === 'judge') {
    return question.answer === 'true' ? '正确' : '错误'
  }
  if (question.type === 'single' || question.type === 'multiple') {
    const indices = question.answer.split(',').map(Number)
    return indices.map(i => String.fromCharCode(65 + i)).join('、')
  }
  return question.answer
}

const loadCategories = async () => {
  try {
    const response = await axios.get('/api/categories')
    categories.value = response.data
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

const loadTotalQuestions = async () => {
  try {
    const response = await axios.get('/api/questions')
    totalQuestions.value = response.data.length
  } catch (error) {
    console.error('加载题目数量失败:', error)
  }
}

const startQuiz = async () => {
  try {
    const response = await axios.post('/api/quiz/start', {
      mode: quizConfig.value.mode,
      count: quizConfig.value.count,
      category: quizConfig.value.category
    })
    
    questionIds.value = response.data.question_ids
    totalQuestionsInQuiz.value = response.data.total
    
    if (totalQuestionsInQuiz.value === 0) {
      alert('没有找到符合条件的题目')
      return
    }
    
    correctCount.value = 0
    wrongCount.value = 0
    answerResults.value = []
    currentIndex.value = 0
    
    isStarted.value = true
    isFinished.value = false
    
    await loadCurrentQuestion()
  } catch (error) {
    console.error('开始答题失败:', error)
    alert('开始答题失败，请重试')
  }
}

const loadCurrentQuestion = async () => {
  try {
    const questionId = questionIds.value[currentIndex.value]
    const response = await axios.get(`/api/questions/${questionId}`)
    currentQuestion.value = response.data
    
    selectedAnswer.value = ''
    selectedAnswers.value = []
    fillAnswer.value = ''
    isSubmitted.value = false
    isCorrect.value = false
    correctIndices.value = []
    
    const answerResponse = await axios.get(`/api/answers/${questionId}`)
    if (answerResponse.data.answered) {
      isSubmitted.value = true
      isCorrect.value = answerResponse.data.is_correct
      correctIndices.value = answerResponse.data.answer.split(',').map(Number)
      
      const userAnswer = answerResponse.data.user_answer
      
      if (currentQuestion.value.type === 'single') {
        selectedAnswer.value = userAnswer
      } else if (currentQuestion.value.type === 'multiple') {
        selectedAnswers.value = userAnswer.split(',').filter(Boolean)
        selectedAnswer.value = userAnswer
      } else if (currentQuestion.value.type === 'judge') {
        selectedAnswer.value = userAnswer
      } else if (currentQuestion.value.type === 'fill') {
        fillAnswer.value = userAnswer
        selectedAnswer.value = userAnswer
      }
    }
  } catch (error) {
    console.error('加载题目失败:', error)
  }
}

const isQuestionAnswered = (questionId) => {
  return answerResults.value.some(r => r.questionId === questionId)
}

const selectSingleAnswer = async (index) => {
  selectedAnswer.value = String(index)
  await submitAnswer()
}

const toggleMultipleAnswer = (index) => {
  const idx = String(index)
  const pos = selectedAnswers.value.indexOf(idx)
  if (pos > -1) {
    selectedAnswers.value.splice(pos, 1)
  } else {
    selectedAnswers.value.push(idx)
  }
  selectedAnswers.value.sort((a, b) => Number(a) - Number(b))
}

const submitMultipleAnswer = async () => {
  selectedAnswer.value = selectedAnswers.value.join(',')
  await submitAnswer()
}

const selectJudgeAnswer = async (answer) => {
  selectedAnswer.value = answer
  await submitAnswer()
}

const submitFillAnswer = async () => {
  selectedAnswer.value = fillAnswer.value.trim()
  await submitAnswer()
}

const submitAnswer = async () => {
  try {
    const response = await axios.post('/api/quiz/submit', {
      question_id: currentQuestion.value.id,
      user_answer: selectedAnswer.value
    })
    
    isSubmitted.value = true
    isCorrect.value = response.data.is_correct
    
    correctIndices.value = response.data.correct_answer.split(',').map(Number)
    
    if (response.data.already_submitted) {
      return
    }
    
    if (isCorrect.value) {
      correctCount.value++
    } else {
      wrongCount.value++
    }
    
    answerResults.value.push({
      questionId: currentQuestion.value.id,
      isCorrect: isCorrect.value,
      userAnswer: selectedAnswer.value,
      correctAnswer: response.data.correct_answer
    })
  } catch (error) {
    console.error('提交答案失败:', error)
    alert('提交失败，请重试')
  }
}

const toggleFavorite = async () => {
  try {
    const response = await axios.post(`/api/questions/${currentQuestion.value.id}/favorite`)
    currentQuestion.value.is_favorite = response.data.is_favorite
  } catch (error) {
    console.error('切换收藏失败:', error)
  }
}

const prevQuestion = async () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
    await loadCurrentQuestion()
  }
}

const nextQuestion = async () => {
  if (currentIndex.value < totalQuestionsInQuiz.value - 1) {
    currentIndex.value++
    await loadCurrentQuestion()
  }
}

const finishQuiz = () => {
  isFinished.value = true
}

const restartQuiz = () => {
  isStarted.value = false
  isFinished.value = false
  quizConfig.value.count = Math.min(quizConfig.value.count, totalQuestions.value)
}

onMounted(() => {
  loadCategories()
  loadTotalQuestions()
})
</script>
