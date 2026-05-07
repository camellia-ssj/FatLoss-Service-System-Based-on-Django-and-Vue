import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginAPI, register as registerAPI, getUserInfo } from '@/api/user'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  
  const user = computed(() => userInfo.value || {
    username: '游客',
    avatar: 'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png'
  })

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUserInfo = (info) => {
    userInfo.value = info
  }

  const login = async (credentials) => {
    try {
      const res = await loginAPI(credentials)
      setToken(res.token)
      setUserInfo(res.user)
      return res
    } catch (error) {
      console.error('Login error:', error)
      throw error
    }
  }

  const register = async (data) => {
    try {
      const res = await registerAPI(data)
      return res
    } catch (error) {
      console.error('Register error:', error)
      throw error
    }
  }

  const fetchUserInfo = async () => {
    if (!token.value) return
    try {
      const res = await getUserInfo()
      setUserInfo(res)
    } catch (error) {
      console.error('Fetch user info error:', error)
    }
  }

  const logout = () => {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  return {
    token,
    userInfo,
    user,
    isLoggedIn,
    setToken,
    setUserInfo,
    login,
    register,
    fetchUserInfo,
    logout
  }
})
