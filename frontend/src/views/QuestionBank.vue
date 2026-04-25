<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="fs-xl fw-bold">题库管理</h1>
      <div class="flex gap-2">
        <button class="btn btn-outline" @click="exportData">
          <span>📤</span>
          <span>导出</span>
        </button>
        <label class="btn btn-outline">
          <span>📥</span>
          <span>导入</span>
          <input type="file" accept=".json" @change="importData" style="display: none" />
        </label>
        <button class="btn btn-primary" @click="openAddModal">
          <span>➕</span>
          <span>新增题目</span>
        </button>
      </div>
    </div>

    <div class="card mb-6">
      <div class="flex gap-3 items-center">
        <div style="flex: 1">
          <input
            v-model="searchText"
            type="text"
            class="input"
            placeholder="搜索题目内容或解析..."
            @input="debouncedSearch"
          />
        </div>
        <select v-model="selectedCategory" class="input select" style="width: 200px" @change="loadQuestions">
          <option value="">全部分类</option>
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>

    <div v-else-if="questions.length === 0" class="empty-state">
      <div class="empty-icon">📚</div>
      <div class="empty-text">暂无题目</div>
      <div class="empty-hint">点击"新增题目"添加第一道题</div>
    </div>

    <div v-else>
      <div
        v-for="question in questions"
        :key="question.id"
        class="card question-card"
        @click="openViewModal(question)"
      >
        <div class="question-header">
          <div class="flex items-center gap-2" style="flex: 1">
            <span :class="getTypeBadgeClass(question.type)">
              {{ getTypeLabel(question.type) }}
            </span>
            <span v-if="question.is_favorite" class="text-danger">⭐</span>
          </div>
          <div class="question-category">{{ question.category || '未分类' }}</div>
        </div>
        <div class="question-content">{{ question.content }}</div>
      </div>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <div class="modal-header">
          <h2 class="modal-title">
            {{ isEditMode ? (currentQuestion.id ? '编辑题目' : '新增题目') : '题目详情' }}
          </h2>
          <button class="modal-close" @click="closeModal">&times;</button>
        </div>
        <div class="modal-body">
          <template v-if="!isEditMode && !isAddMode">
            <div class="mb-4">
              <span :class="getTypeBadgeClass(currentQuestion.type)">
                {{ getTypeLabel(currentQuestion.type) }}
              </span>
              <span class="badge badge-info" style="margin-left: 8px">
                {{ currentQuestion.category || '未分类' }}
              </span>
            </div>
            <div class="mb-4">
              <div class="form-label">题干</div>
              <p class="fs-lg">{{ currentQuestion.content }}</p>
            </div>
            <div v-if="currentQuestion.options && currentQuestion.options.length > 0" class="mb-4">
              <div class="form-label">选项</div>
              <div v-for="(option, index) in currentQuestion.options" :key="index" class="option-card" style="cursor: default">
                <div class="flex items-center">
                  <span class="option-label">{{ String.fromCharCode(65 + index) }}</span>
                  <span>{{ option }}</span>
                </div>
              </div>
            </div>
            <div class="mb-4">
              <div class="form-label">正确答案</div>
              <p class="text-success fw-bold">{{ formatAnswer(currentQuestion) }}</p>
            </div>
            <div v-if="currentQuestion.explanation" class="mb-4">
              <div class="form-label">解析</div>
              <p>{{ currentQuestion.explanation }}</p>
            </div>
          </template>

          <template v-else>
            <div class="form-group">
              <label class="form-label">题型 <span class="text-danger">*</span></label>
              <select v-model="formData.type" class="input select" @change="resetOptions">
                <option value="single">单选题</option>
                <option value="multiple">多选题</option>
                <option value="judge">判断题</option>
                <option value="fill">填空题</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">题干 <span class="text-danger">*</span></label>
              <textarea v-model="formData.content" class="input textarea" placeholder="请输入题目内容"></textarea>
            </div>

            <div v-if="formData.type === 'single' || formData.type === 'multiple'" class="form-group">
              <label class="form-label">选项 <span class="text-danger">*</span></label>
              <div class="mb-2" v-for="(option, index) in formData.options" :key="index">
                <div class="flex gap-2 items-center">
                  <span class="option-label" style="width: 36px; height: 36px; line-height: 36px">
                    {{ String.fromCharCode(65 + index) }}
                  </span>
                  <input
                    v-model="formData.options[index]"
                    class="input"
                    :placeholder="'选项 ' + String.fromCharCode(65 + index)"
                  />
                  <button
                    v-if="formData.options.length > 2"
                    class="btn btn-danger btn-sm"
                    @click="removeOption(index)"
                  >
                    删除
                  </button>
                </div>
              </div>
              <button v-if="formData.options.length < 6" class="btn btn-outline btn-sm" @click="addOption">
                + 添加选项
              </button>
            </div>

            <div class="form-group">
              <label class="form-label">正确答案 <span class="text-danger">*</span></label>
              <template v-if="formData.type === 'judge'">
                <div class="flex gap-3">
                  <label class="flex items-center gap-2 cursor-pointer">
                    <input type="radio" v-model="formData.answer" value="true" />
                    <span>正确</span>
                  </label>
                  <label class="flex items-center gap-2 cursor-pointer">
                    <input type="radio" v-model="formData.answer" value="false" />
                    <span>错误</span>
                  </label>
                </div>
              </template>
              <template v-else-if="formData.type === 'single' && formData.options.length > 0">
                <div class="flex gap-3 flex-wrap">
                  <label
                    v-for="(option, index) in formData.options"
                    :key="index"
                    class="flex items-center gap-2 cursor-pointer"
                  >
                    <input type="radio" v-model="formData.answer" :value="String(index)" />
                    <span>{{ String.fromCharCode(65 + index) }}</span>
                  </label>
                </div>
              </template>
              <template v-else-if="formData.type === 'multiple' && formData.options.length > 0">
                <div class="flex gap-3 flex-wrap">
                  <label
                    v-for="(option, index) in formData.options"
                    :key="index"
                    class="flex items-center gap-2 cursor-pointer"
                  >
                    <input
                      type="checkbox"
                      :checked="multipleAnswer.includes(String(index))"
                      @change="toggleMultipleAnswer(index)"
                    />
                    <span>{{ String.fromCharCode(65 + index) }}</span>
                  </label>
                </div>
                <div class="form-hint">请选择所有正确选项</div>
              </template>
              <template v-else>
                <input v-model="formData.answer" class="input" placeholder="请输入正确答案" />
              </template>
            </div>

            <div class="form-group">
              <label class="form-label">解析</label>
              <textarea v-model="formData.explanation" class="input textarea" placeholder="请输入答案解析"></textarea>
            </div>

            <div class="form-group">
              <label class="form-label">分类</label>
              <select v-model="formData.category" class="input select">
                <option value="">未分类</option>
                <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
              </select>
              <div class="form-hint">或输入新分类：</div>
              <input v-model="newCategory" class="input" placeholder="输入新分类名称" style="margin-top: 8px" />
            </div>
          </template>
        </div>
        <div class="modal-footer">
          <template v-if="!isEditMode && !isAddMode">
            <button class="btn btn-outline" @click="startEdit">编辑</button>
            <button class="btn btn-danger" @click="confirmDelete">删除</button>
          </template>
          <template v-else>
            <button class="btn btn-default" @click="closeModal">取消</button>
            <button class="btn btn-primary" @click="saveQuestion" :disabled="!isFormValid">
              保存
            </button>
          </template>
        </div>
      </div>
    </div>

    <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="showDeleteConfirm = false">
      <div class="modal" style="max-width: 400px">
        <div class="modal-body text-center">
          <div class="text-danger fs-2xl mb-4">⚠️</div>
          <h3 class="fs-lg fw-bold mb-2">确认删除</h3>
          <p class="text-secondary mb-6">确定要删除这道题目吗？此操作无法撤销。</p>
          <div class="flex gap-3 justify-center">
            <button class="btn btn-default" @click="showDeleteConfirm = false">取消</button>
            <button class="btn btn-danger" @click="deleteQuestion">确认删除</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const questions = ref([])
const categories = ref([])
const loading = ref(false)
const searchText = ref('')
const selectedCategory = ref('')

const showModal = ref(false)
const currentQuestion = ref({})
const isEditMode = ref(false)
const isAddMode = ref(false)
const showDeleteConfirm = ref(false)

const formData = ref({
  type: 'single',
  content: '',
  options: ['', '', '', ''],
  answer: '',
  explanation: '',
  category: ''
})
const newCategory = ref('')
const multipleAnswer = ref([])

let searchTimer = null

const debouncedSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    loadQuestions()
  }, 300)
}

const loadQuestions = async () => {
  loading.value = true
  try {
    const params = {}
    if (searchText.value) params.search = searchText.value
    if (selectedCategory.value) params.category = selectedCategory.value
    
    const response = await axios.get('/api/questions', { params })
    questions.value = response.data
  } catch (error) {
    console.error('加载题目失败:', error)
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await axios.get('/api/categories')
    categories.value = response.data
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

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

const openAddModal = () => {
  isAddMode.value = true
  isEditMode.value = false
  resetForm()
  showModal.value = true
}

const openViewModal = (question) => {
  currentQuestion.value = { ...question }
  isEditMode.value = false
  isAddMode.value = false
  showModal.value = true
}

const startEdit = () => {
  isEditMode.value = true
  formData.value = {
    type: currentQuestion.value.type,
    content: currentQuestion.value.content,
    options: currentQuestion.value.options ? [...currentQuestion.value.options] : ['', '', '', ''],
    answer: currentQuestion.value.answer,
    explanation: currentQuestion.value.explanation || '',
    category: currentQuestion.value.category || ''
  }
  if (formData.value.type === 'multiple') {
    multipleAnswer.value = formData.value.answer.split(',').filter(Boolean)
  }
}

const resetForm = () => {
  formData.value = {
    type: 'single',
    content: '',
    options: ['', '', '', ''],
    answer: '',
    explanation: '',
    category: ''
  }
  newCategory.value = ''
  multipleAnswer.value = []
}

const closeModal = () => {
  showModal.value = false
  isEditMode.value = false
  isAddMode.value = false
  resetForm()
}

const resetOptions = () => {
  if (formData.value.type === 'single' || formData.value.type === 'multiple') {
    if (formData.value.options.length < 2) {
      formData.value.options = ['', '', '', '']
    }
  }
  multipleAnswer.value = []
  formData.value.answer = ''
}

const addOption = () => {
  if (formData.value.options.length < 6) {
    formData.value.options.push('')
  }
}

const removeOption = (index) => {
  if (formData.value.options.length > 2) {
    formData.value.options.splice(index, 1)
  }
}

const toggleMultipleAnswer = (index) => {
  const idx = String(index)
  const pos = multipleAnswer.value.indexOf(idx)
  if (pos > -1) {
    multipleAnswer.value.splice(pos, 1)
  } else {
    multipleAnswer.value.push(idx)
  }
  multipleAnswer.value.sort((a, b) => Number(a) - Number(b))
  formData.value.answer = multipleAnswer.value.join(',')
}

const isFormValid = computed(() => {
  if (!formData.value.content.trim()) return false
  if (!formData.value.answer.trim()) return false
  
  if (formData.value.type === 'single' || formData.value.type === 'multiple') {
    const validOptions = formData.value.options.filter(o => o.trim())
    if (validOptions.length < 2) return false
  }
  
  return true
})

const saveQuestion = async () => {
  try {
    const category = newCategory.value.trim() || formData.value.category
    
    const data = {
      type: formData.value.type,
      content: formData.value.content.trim(),
      answer: formData.value.answer.trim(),
      explanation: formData.value.explanation.trim(),
      category: category
    }
    
    if (formData.value.type === 'single' || formData.value.type === 'multiple') {
      data.options = formData.value.options.filter(o => o.trim())
    }
    
    if (isEditMode.value && currentQuestion.value.id) {
      await axios.put(`/api/questions/${currentQuestion.value.id}`, data)
    } else {
      await axios.post('/api/questions', data)
    }
    
    closeModal()
    await loadQuestions()
    await loadCategories()
  } catch (error) {
    console.error('保存题目失败:', error)
    alert('保存失败，请重试')
  }
}

const confirmDelete = () => {
  showDeleteConfirm.value = true
}

const deleteQuestion = async () => {
  try {
    await axios.delete(`/api/questions/${currentQuestion.value.id}`)
    showDeleteConfirm.value = false
    closeModal()
    await loadQuestions()
  } catch (error) {
    console.error('删除题目失败:', error)
    alert('删除失败，请重试')
  }
}

const exportData = async () => {
  try {
    const response = await axios.get('/api/export')
    const dataStr = JSON.stringify(response.data, null, 2)
    const blob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `quiz-data-${new Date().toISOString().slice(0, 10)}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请重试')
  }
}

const importData = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  
  try {
    const text = await file.text()
    const data = JSON.parse(text)
    const response = await axios.post('/api/import', data)
    alert(`导入成功，共导入 ${response.data.imported_count} 道题目`)
    await loadQuestions()
    await loadCategories()
  } catch (error) {
    console.error('导入失败:', error)
    alert('导入失败，请检查文件格式')
  } finally {
    event.target.value = ''
  }
}

onMounted(() => {
  loadQuestions()
  loadCategories()
})
</script>
