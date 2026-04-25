<template>
  <div>
    <h1 class="fs-xl fw-bold mb-6">设置</h1>

    <div class="card mb-6">
      <h2 class="fs-lg fw-bold mb-4">外观设置</h2>
      <div class="flex items-center justify-between">
        <div>
          <div class="fw-bold mb-1">主题模式</div>
          <div class="text-secondary">选择亮色或暗色主题</div>
        </div>
        <div class="flex gap-3">
          <button
            class="btn"
            :class="!isDark ? 'btn-primary' : 'btn-outline'"
            @click="toggleTheme(false)"
          >
            ☀️ 亮色
          </button>
          <button
            class="btn"
            :class="isDark ? 'btn-primary' : 'btn-outline'"
            @click="toggleTheme(true)"
          >
            🌙 暗色
          </button>
        </div>
      </div>
    </div>

    <div class="card mb-6">
      <h2 class="fs-lg fw-bold mb-4">数据管理</h2>
      
      <div class="mb-6">
        <div class="flex items-center justify-between">
          <div>
            <div class="fw-bold mb-1">导出全部数据</div>
            <div class="text-secondary">将所有题目数据导出为JSON文件</div>
          </div>
          <button class="btn btn-outline" @click="exportData">
            📤 导出数据
          </button>
        </div>
      </div>

      <div class="mb-6" style="border-top: 1px solid var(--border-color); padding-top: 20px">
        <div class="flex items-center justify-between">
          <div>
            <div class="fw-bold mb-1">导入数据</div>
            <div class="text-secondary">从JSON文件导入题目数据</div>
          </div>
          <label class="btn btn-outline">
            📥 导入数据
            <input type="file" accept=".json" @change="importData" style="display: none" />
          </label>
        </div>
      </div>

      <div style="border-top: 1px solid var(--border-color); padding-top: 20px">
        <div class="flex items-center justify-between">
          <div>
            <div class="fw-bold mb-1">清空所有数据</div>
            <div class="text-secondary text-danger">删除所有题目、答题记录和错题本</div>
          </div>
          <button class="btn btn-danger" @click="confirmClear">
            🗑️ 清空数据
          </button>
        </div>
      </div>
    </div>

    <div class="card">
      <h2 class="fs-lg fw-bold mb-4">关于</h2>
      <div class="text-secondary">
        <p class="mb-2">本地离线刷题系统</p>
        <p class="mb-2">版本：1.0.0</p>
        <p>技术栈：Vue 3 + Flask + SQLite</p>
      </div>
    </div>

    <div v-if="showClearConfirm" class="modal-overlay" @click.self="showClearConfirm = false">
      <div class="modal" style="max-width: 450px">
        <div class="modal-body text-center">
          <div class="text-danger fs-2xl mb-4">⚠️</div>
          <h3 class="fs-lg fw-bold mb-2">确认清空所有数据？</h3>
          <p class="text-secondary mb-2">此操作将删除：</p>
          <ul class="text-secondary mb-6" style="list-style: none; padding: 0">
            <li>• 所有题目数据</li>
            <li>• 所有答题记录</li>
            <li>• 所有错题记录</li>
          </ul>
          <p class="text-danger mb-6 fw-bold">此操作无法撤销！</p>
          
          <div class="mb-6">
            <div class="form-label text-left">请输入"确认清空"以继续</div>
            <input
              v-model="confirmText"
              class="input"
              placeholder="请输入确认文字"
              @keyup.enter="confirmText === '确认清空' && clearData()"
            />
          </div>

          <div class="flex gap-3 justify-center">
            <button class="btn btn-default" @click="showClearConfirm = false">取消</button>
            <button
              class="btn btn-danger"
              @click="clearData"
              :disabled="confirmText !== '确认清空'"
            >
              确认清空
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showImportSuccess" class="modal-overlay" @click.self="showImportSuccess = false">
      <div class="modal" style="max-width: 400px">
        <div class="modal-body text-center">
          <div class="text-success fs-2xl mb-4">✅</div>
          <h3 class="fs-lg fw-bold mb-2">导入成功</h3>
          <p class="text-secondary mb-6">
            共导入 {{ importCount }} 道题目
          </p>
          <button class="btn btn-primary" @click="showImportSuccess = false">
            确定
          </button>
        </div>
      </div>
    </div>

    <div v-if="showClearSuccess" class="modal-overlay" @click.self="showClearSuccess = false">
      <div class="modal" style="max-width: 400px">
        <div class="modal-body text-center">
          <div class="text-success fs-2xl mb-4">✅</div>
          <h3 class="fs-lg fw-bold mb-2">数据已清空</h3>
          <p class="text-secondary mb-6">
            所有数据已成功删除
          </p>
          <button class="btn btn-primary" @click="showClearSuccess = false">
            确定
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import axios from 'axios'

const isDark = ref(false)
const showClearConfirm = ref(false)
const showImportSuccess = ref(false)
const showClearSuccess = ref(false)
const confirmText = ref('')
const importCount = ref(0)

const loadTheme = () => {
  const savedTheme = localStorage.getItem('theme')
  isDark.value = savedTheme === 'dark'
}

const applyTheme = (dark) => {
  if (dark) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
  localStorage.setItem('theme', dark ? 'dark' : 'light')
}

const toggleTheme = (dark) => {
  isDark.value = dark
  applyTheme(dark)
}

watch(isDark, (newValue) => {
  applyTheme(newValue)
})

const exportData = async () => {
  try {
    const response = await axios.get('/api/export')
    const dataStr = JSON.stringify(response.data, null, 2)
    const blob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `quiz-backup-${new Date().toISOString().slice(0, 10)}.json`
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
    importCount.value = response.data.imported_count
    showImportSuccess.value = true
  } catch (error) {
    console.error('导入失败:', error)
    alert('导入失败，请检查文件格式')
  } finally {
    event.target.value = ''
  }
}

const confirmClear = () => {
  confirmText.value = ''
  showClearConfirm.value = true
}

const clearData = async () => {
  if (confirmText.value !== '确认清空') return
  
  try {
    await axios.post('/api/clear')
    showClearConfirm.value = false
    confirmText.value = ''
    showClearSuccess.value = true
  } catch (error) {
    console.error('清空数据失败:', error)
    alert('清空失败，请重试')
  }
}

onMounted(() => {
  loadTheme()
  applyTheme(isDark.value)
})
</script>
