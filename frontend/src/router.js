import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('@/views/Chat.vue'),
    meta: { title: '小予乐' }
  },
  {
    path: '/vocab',
    name: 'Vocab',
    component: () => import('@/views/Vocab.vue'),
    meta: { title: '词汇查询' }
  },
  {
    path: '/learning',
    name: 'Learning',
    component: () => import('@/views/Learning.vue'),
    meta: { title: '学习中心' }
  },
  {
    path: '/news',
    name: 'News',
    component: () => import('@/views/News.vue'),
    meta: { title: '资讯' }
  },
  {
    path: '/doc-qa',
    name: 'DocQA',
    component: () => import('@/views/DocQA.vue'),
    meta: { title: '文档问答' }
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 小予乐` : '小予乐'
  next()
})

export default router
