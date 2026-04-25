<template>
  <div :class="{ 'dark': isDark }">
    <nav class="navbar">
      <div class="navbar-container">
        <router-link to="/" class="navbar-brand">
          <div class="navbar-logo">Q</div>
          <span class="navbar-title">本地离线刷题系统</span>
        </router-link>
        <div class="navbar-nav">
          <router-link to="/bank" class="nav-link" active-class="active">
            <span>📚</span>
            <span>题库</span>
          </router-link>
          <router-link to="/quiz" class="nav-link" active-class="active">
            <span>✍️</span>
            <span>答题</span>
          </router-link>
          <router-link to="/wrong" class="nav-link" active-class="active">
            <span>📝</span>
            <span>错题本</span>
          </router-link>
          <router-link to="/stats" class="nav-link" active-class="active">
            <span>📊</span>
            <span>统计</span>
          </router-link>
          <router-link to="/settings" class="nav-link" active-class="active">
            <span>⚙️</span>
            <span>设置</span>
          </router-link>
        </div>
      </div>
    </nav>
    <main class="main-container">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'

const isDark = ref(false)

onMounted(() => {
  const savedTheme = localStorage.getItem('theme')
  isDark.value = savedTheme === 'dark'
})

watch(isDark, (newValue) => {
  localStorage.setItem('theme', newValue ? 'dark' : 'light')
})
</script>
