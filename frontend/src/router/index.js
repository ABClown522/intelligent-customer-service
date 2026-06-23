import { createRouter, createWebHistory } from 'vue-router'
import store from '@/store'

// 路由懒加载
const Layout = () => import('@/views/layout/index.vue')
const Login = () => import('@/views/login/index.vue')
const Dashboard = () => import('@/views/dashboard/index.vue')
const Chat = () => import('@/views/chat/index.vue')
const KnowledgeBase = () => import('@/views/knowledge/base.vue')
const KnowledgeFAQ = () => import('@/views/knowledge/faq.vue')
const SystemConfig = () => import('@/views/system/config.vue')
const UserManagement = () => import('@/views/system/user.vue')
const Analytics = () => import('@/views/analytics/index.vue')

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: Dashboard,
        meta: { title: '仪表板', icon: 'Odometer' }
      },
      {
        path: 'chat',
        name: 'Chat',
        component: Chat,
        meta: { title: '智能客服', icon: 'ChatDotRound' }
      },
      {
        path: 'knowledge',
        name: 'Knowledge',
        redirect: '/knowledge/base',
        meta: { title: '知识库管理', icon: 'Notebook' },
        children: [
          {
            path: 'base',
            name: 'KnowledgeBase',
            component: KnowledgeBase,
            meta: { title: '知识库' }
          },
          {
            path: 'faq',
            name: 'KnowledgeFAQ',
            component: KnowledgeFAQ,
            meta: { title: '常见问题' }
          }
        ]
      },
      {
        path: 'system',
        name: 'System',
        redirect: '/system/config',
        meta: { title: '系统管理', icon: 'Setting' },
        children: [
          {
            path: 'config',
            name: 'SystemConfig',
            component: SystemConfig,
            meta: { title: '系统配置' }
          },
          {
            path: 'user',
            name: 'UserManagement',
            component: UserManagement,
            meta: { title: '用户管理' }
          }
        ]
      },
      {
        path: 'analytics',
        name: 'Analytics',
        component: Analytics,
        meta: { title: '数据分析', icon: 'TrendCharts' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard'
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title 
    ? `${to.meta.title} - ${process.env.VUE_APP_TITLE}`
    : process.env.VUE_APP_TITLE
  
  // 检查是否需要登录
  if (to.meta.requiresAuth !== false) {
    const token = store.getters['user/token']
    if (!token && to.path !== '/login') {
      next('/login')
      return
    }
  }
  
  // 如果已经登录，访问登录页则重定向到首页
  if (to.path === '/login' && store.getters['user/token']) {
    next('/dashboard')
    return
  }
  
  next()
})

// 路由后置守卫
router.afterEach((to) => {
  // 滚动到顶部
  window.scrollTo(0, 0)
  
  // 记录访问历史
  store.commit('app/ADD_VISITED_VIEW', to)
})

export default router