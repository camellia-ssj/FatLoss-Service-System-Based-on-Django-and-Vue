import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('fitmate_token') || '')
  const user = ref(JSON.parse(localStorage.getItem('fitmate_user') || 'null'))
  const loading = ref(false)

  const isAuthenticated = computed(() => !!token.value)

  const persist = (payload) => {
    token.value = payload.token
    user.value = payload.user
    localStorage.setItem('fitmate_token', payload.token)
    localStorage.setItem('fitmate_user', JSON.stringify(payload.user))
  }

  const clear = () => {
    token.value = ''
    user.value = null
    localStorage.removeItem('fitmate_token')
    localStorage.removeItem('fitmate_user')
  }

  const login = async (form) => {
    loading.value = true
    try {
      const { data } = await api.post('/api/auth/login/', form)
      persist(data)
      return { ok: true }
    } catch (error) {
      return { ok: false, message: error.response?.data?.message || '登录失败，请稍后重试' }
    } finally {
      loading.value = false
    }
  }

  const register = async (form) => {
    loading.value = true
    try {
      const { data } = await api.post('/api/auth/register/', form)
      persist(data)
      return { ok: true }
    } catch (error) {
      return { ok: false, message: error.response?.data?.message || '注册失败，请检查输入' }
    } finally {
      loading.value = false
    }
  }

  const fetchUser = async () => {
    if (!token.value) return
    const { data } = await api.get('/api/auth/user/')
    user.value = data
    localStorage.setItem('fitmate_user', JSON.stringify(data))
    return data
  }

  const updateProfile = async (payload) => {
    const { data } = await api.put('/api/auth/profile/', payload)
    user.value = data
    localStorage.setItem('fitmate_user', JSON.stringify(data))
    return data
  }

  const logout = () => {
    clear()
  }

  return {
    token,
    user,
    loading,
    isAuthenticated,
    login,
    register,
    fetchUser,
    updateProfile,
    logout,
    clear
  }
})
