import { createRouter, createWebHistory } from 'vue-router'
import QuestionBank from '../views/QuestionBank.vue'
import Quiz from '../views/Quiz.vue'
import WrongAnswers from '../views/WrongAnswers.vue'
import Statistics from '../views/Statistics.vue'
import Settings from '../views/Settings.vue'

const routes = [
  {
    path: '/',
    redirect: '/bank'
  },
  {
    path: '/bank',
    name: 'QuestionBank',
    component: QuestionBank,
    meta: { title: '题库' }
  },
  {
    path: '/quiz',
    name: 'Quiz',
    component: Quiz,
    meta: { title: '答题' }
  },
  {
    path: '/wrong',
    name: 'WrongAnswers',
    component: WrongAnswers,
    meta: { title: '错题本' }
  },
  {
    path: '/stats',
    name: 'Statistics',
    component: Statistics,
    meta: { title: '统计' }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: { title: '设置' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title} - 本地离线刷题系统`
  next()
})

export default router
