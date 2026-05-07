<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="brand">
        <span class="brand-mark">K</span>
        <div>
          <h1>燃刻</h1>
          <p class="muted">轻量记录你的减脂日常</p>
        </div>
      </div>

      <div class="switcher">
        <button :class="['switch-btn', { active: mode === 'login' }]" @click="mode = 'login'">登录</button>
        <button :class="['switch-btn', { active: mode === 'register' }]" @click="mode = 'register'">注册</button>
      </div>

      <form class="form" @submit.prevent="submit">
        <input v-model.trim="form.username" placeholder="用户名" />
        <input v-if="mode === 'register'" v-model.trim="form.email" placeholder="邮箱" />
        <input v-model="form.password" type="password" placeholder="密码" />
        <button class="primary-btn submit-btn" :disabled="auth.loading">{{ auth.loading ? '提交中...' : mode === 'login' ? '进入应用' : '创建账号' }}</button>
      </form>
    </div>

    <ToastMessage :show="!!message" :message="message" />
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const auth = useAuthStore()
const mode = ref('login')
const message = ref('')
const form = reactive({ username: '', email: '', password: '' })

const flash = (text) => {
  message.value = text
  setTimeout(() => {
    message.value = ''
  }, 2200)
}

const submit = async () => {
  const action = mode.value === 'login' ? auth.login : auth.register
  const payload = mode.value === 'login'
    ? { username: form.username, password: form.password }
    : { username: form.username, email: form.email, password: form.password }

  const result = await action(payload)
  if (result.ok) {
    flash(mode.value === 'login' ? '登录成功' : '注册成功')
    setTimeout(() => router.push('/dashboard'), 300)
  } else {
    flash(result.message)
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 20px;
  background: linear-gradient(180deg, #fbfcfe 0%, #f3f6fb 100%);
}

.auth-card {
  width: min(420px, 100%);
  background: #fff;
  border-radius: 28px;
  padding: 24px;
  box-shadow: 0 18px 50px rgba(15, 23, 42, 0.08);
  border: 1px solid #edf0f5;
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 22px;
}

.brand-mark {
  width: 48px;
  height: 48px;
  border-radius: 16px;
  display: grid;
  place-items: center;
  background: linear-gradient(180deg, #31d56f 0%, #1db954 100%);
  color: #fff;
  font-size: 1.3rem;
  font-weight: 800;
}

.brand h1 {
  margin: 0 0 4px;
  font-size: 1.7rem;
}

.switcher {
  margin: 18px 0;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  padding: 4px;
  border-radius: 18px;
  background: #f4f7fa;
}

.switch-btn {
  border: none;
  border-radius: 14px;
  background: transparent;
  color: var(--muted);
  padding: 12px;
}

.switch-btn.active {
  background: #fff;
  color: var(--text);
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
  font-weight: 700;
}

.form {
  display: grid;
  gap: 12px;
}

.submit-btn {
  margin-top: 6px;
}
</style>
