import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/auth', name: 'auth', component: () => import('@/views/AuthView.vue'), meta: { guestOnly: true } },
  { path: '/dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue'), meta: { requiresAuth: true } },
  { path: '/dashboard/goals', name: 'dashboard-goals', component: () => import('@/views/GoalListView.vue'), meta: { requiresAuth: true } },
  { path: '/learn', name: 'learn', component: () => import('@/views/LearnView.vue'), meta: { requiresAuth: true } },
  { path: '/learn/course/:id', name: 'course-detail', component: () => import('@/views/VideoDetail.vue'), meta: { requiresAuth: true } },
  { path: '/learn/article/:id', name: 'article-detail', component: () => import('@/views/ArticleDetail.vue'), meta: { requiresAuth: true } },
  { path: '/community', name: 'community', component: () => import('@/views/CommunityView.vue'), meta: { requiresAuth: true } },
  { path: '/community/publish', name: 'community-publish', component: () => import('@/views/PublishPostView.vue'), meta: { requiresAuth: true } },
  { path: '/community/post/:id', name: 'post-detail', component: () => import('@/views/PostDetail.vue'), meta: { requiresAuth: true } },
  { path: '/community/user/:id', name: 'user-home', component: () => import('@/views/UserHomeView.vue'), meta: { requiresAuth: true } },
  { path: '/shop', name: 'shop', component: () => import('@/views/ShopView.vue'), meta: { requiresAuth: true } },
  { path: '/shop/addresses', name: 'shop-addresses', component: () => import('@/views/AddressView.vue'), meta: { requiresAuth: true } },
  { path: '/shop/orders', name: 'shop-orders', component: () => import('@/views/OrderView.vue'), meta: { requiresAuth: true } },
  { path: '/shop/orders/:id', name: 'shop-order-detail', component: () => import('@/views/OrderDetailView.vue'), meta: { requiresAuth: true } },
  { path: '/shop/product/:id', name: 'product-detail', component: () => import('@/views/ProductDetail.vue'), meta: { requiresAuth: true } },
  { path: '/me', name: 'me', component: () => import('@/views/ProfileView.vue'), meta: { requiresAuth: true } },
  { path: '/me/edit', name: 'me-edit', component: () => import('@/views/ProfileEditView.vue'), meta: { requiresAuth: true } },
  { path: '/me/:type(following|followers|mutuals)', name: 'me-social-list', component: () => import('@/views/MyFollowingView.vue'), meta: { requiresAuth: true } },
  { path: '/me/likes/:mode(posts|courses)?', name: 'me-likes', component: () => import('@/views/MyLikesView.vue'), meta: { requiresAuth: true } },
  { path: '/me/favorites/:mode(posts|courses)?', name: 'me-favorites', component: () => import('@/views/MyFavoritesView.vue'), meta: { requiresAuth: true } },
  { path: '/me/records', name: 'me-records', component: () => import('@/views/RecordsView.vue'), meta: { requiresAuth: true } },
  { path: '/me/records/history', name: 'me-records-history', component: () => import('@/views/RecordHistoryView.vue'), meta: { requiresAuth: true } }
]

const restoreSavedScroll = (position) => {
  const top = Number(position?.top || 0)
  const left = Number(position?.left || 0)
  let attempts = 0

  const restore = () => {
    window.scrollTo({ top, left, behavior: 'auto' })
    attempts += 1
    if (attempts < 18) {
      window.requestAnimationFrame(restore)
    }
  }

  window.requestAnimationFrame(restore)
}

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      restoreSavedScroll(savedPosition)
      return false
    }
    if (to.hash) {
      return { el: to.hash }
    }
    return { top: 0, left: 0 }
  }
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) return '/auth'
  if (to.meta.guestOnly && auth.isAuthenticated) return '/dashboard'
  return true
})

export default router
