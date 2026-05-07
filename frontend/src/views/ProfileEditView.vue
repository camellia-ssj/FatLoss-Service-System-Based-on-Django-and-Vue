<template>
  <div class="edit-page">
    <section class="edit-hero">
      <button class="nav-back" @click="router.back()" aria-label="返回上一页">‹</button>
      <input ref="avatarInput" class="hidden-input" type="file" accept="image/*" @change="handleAvatarUpload" />
    </section>

    <section class="edit-card">
      <div class="avatar-wrap">
        <button class="avatar-button" @click="pickAvatar">
          <div class="avatar" :style="avatarStyle(auth.user?.avatar)">
            <span v-if="!auth.user?.avatar">{{ auth.user?.username?.slice(0,1) || 'U' }}</span>
            <span class="camera-badge">📷</span>
          </div>
          <span class="avatar-label">更换头像</span>
        </button>
      </div>

      <form class="edit-form" @submit.prevent="saveProfile">
        <label class="field-card" for="profile-username">
          <span class="field-title">名字</span>
          <input id="profile-username" v-model="form.username" placeholder="请输入昵称" />
        </label>
        <label class="field-card" for="profile-bio">
          <span class="field-title">简介</span>
          <textarea id="profile-bio" v-model="form.bio" rows="4" placeholder="介绍一下自己吧"></textarea>
        </label>
        <label class="field-card" for="profile-email">
          <span class="field-title">邮箱</span>
          <input id="profile-email" v-model="form.email" placeholder="请输入邮箱" />
        </label>

        <div class="action-row">
          <button type="button" class="ghost-btn action-btn" @click="router.back()">取消</button>
          <button type="submit" class="primary-btn action-btn">保存资料</button>
        </div>
      </form>
    </section>

    <ToastMessage :show="!!toast" :message="toast" />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const auth = useAuthStore()
const toast = ref('')
const avatarInput = ref(null)
const form = reactive({ username: '', email: '', bio: '' })

const flash = (msg) => {
  toast.value = msg
  setTimeout(() => {
    toast.value = ''
  }, 2200)
}

const hydrateForm = () => {
  form.username = auth.user?.username || ''
  form.email = auth.user?.email || ''
  form.bio = auth.user?.bio || ''
}

const avatarStyle = (url) => (url ? { backgroundImage: `url(${url})`, backgroundSize: 'cover', backgroundPosition: 'center' } : {})
const pickAvatar = () => avatarInput.value?.click()

const handleAvatarUpload = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return
  const payload = new FormData()
  payload.append('avatar', file)
  const { data } = await api.post('/api/auth/avatar/', payload, { headers: { 'Content-Type': 'multipart/form-data' } })
  auth.user = data
  localStorage.setItem('fitmate_user', JSON.stringify(data))
  hydrateForm()
  flash('头像已更新')
  event.target.value = ''
}

const saveProfile = async () => {
  await auth.updateProfile(form)
  flash('资料已更新')
  setTimeout(() => router.push('/me'), 260)
}

onMounted(async () => {
  await auth.fetchUser()
  hydrateForm()
})
</script>

<style scoped>
.edit-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #f4f7fb 0%, #eef2f7 100%);
  padding-bottom: 30px;
}

.edit-hero {
  position: relative;
  height: 224px;
  background: radial-gradient(circle at 14% 16%, rgba(255,255,255,.22), transparent 20%), radial-gradient(circle at 84% 14%, rgba(246,255,250,.28), transparent 22%), radial-gradient(circle at 68% 72%, rgba(209,249,227,.22), transparent 28%), linear-gradient(135deg, #71d3a8 0%, #8ee0b8 36%, #b3f0cf 68%, #dffbef 100%);
  border-bottom-left-radius: 32px;
  border-bottom-right-radius: 32px;
  overflow: hidden;
}

.edit-hero::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255,255,255,.04), rgba(255,255,255,0) 34%), radial-gradient(circle at 22% 18%, rgba(255,255,255,.14), transparent 18%), radial-gradient(circle at 76% 16%, rgba(239,255,247,.14), transparent 18%);
  pointer-events: none;
}

.nav-back {
  position: absolute;
  top: 18px;
  left: 14px;
  z-index: 2;
  width: 38px;
  height: 38px;
  border: none;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  font-size: 1.7rem;
  line-height: 1;
}

.edit-card {
  position: relative;
  width: min(720px, calc(100% - 20px));
  margin: -54px auto 0;
  padding: 18px;
  background: #ffffff;
  border-radius: 28px 28px 26px 26px;
  box-shadow: 0 20px 45px rgba(15, 23, 42, 0.1);
  overflow: visible;
}

.avatar-wrap {
  display: flex;
  align-items: center;
  min-height: 118px;
  margin-bottom: 10px;
}

.avatar-button {
  margin-top: 0;
  border: none;
  background: transparent;
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 0;
}

.avatar {
  position: relative;
  width: 108px;
  height: 108px;
  border-radius: 50%;
  overflow: hidden;
  background: linear-gradient(180deg, #d9fbe5, #b3f1c7);
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  border: 4px solid #fff;
  box-shadow: 0 14px 28px rgba(15, 23, 42, 0.12);
  display: grid;
  place-items: center;
  color: #147446;
  font-size: 1.9rem;
  font-weight: 800;
}

.camera-badge {
  position: absolute;
  inset: auto auto 10px 50%;
  transform: translateX(-50%);
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.56);
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 1rem;
}

.avatar-label {
  color: #6b7280;
  font-size: 0.92rem;
}

.edit-form {
  display: grid;
  gap: 14px;
  padding: 0;
  background: #ffffff;
}

.field-card {
  display: grid;
  gap: 10px;
}

.field-title {
  color: #6d7683;
  font-size: 0.9rem;
  font-weight: 700;
}

.field-card textarea {
  resize: none;
}

.action-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 6px;
}

.action-btn {
  min-height: 52px;
  border-radius: 18px;
}

.hidden-input {
  display: none;
}

@media (max-width: 720px) {
  .edit-page {
    padding-bottom: 18px;
  }

  .edit-hero {
    height: 210px;
    border-bottom-left-radius: 26px;
    border-bottom-right-radius: 26px;
  }

  .edit-card {
    width: calc(100% - 12px);
    margin-top: -50px;
    padding: 14px;
  }

  .avatar-wrap {
    min-height: 104px;
    margin-bottom: 8px;
  }

  .avatar {
    width: 96px;
    height: 96px;
  }
}
</style>
