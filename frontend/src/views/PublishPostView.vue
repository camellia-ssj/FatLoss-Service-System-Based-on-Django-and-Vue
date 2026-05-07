<template>
  <AppShell>
    <div class="page-stack">
      <section class="glass-panel compact-panel header-card">
        <button class="nav-back" @click="router.back()"><span>‹</span><em>返回</em></button>
        <div>
          <h2>发布动态</h2>
          <p class="muted">记录今天的训练、饮食或体重变化</p>
        </div>
      </section>

      <section class="glass-panel form-card">
        <textarea v-model="form.content" rows="6" placeholder="写点什么吧，例如：今天完成了 35 分钟快走和拉伸。" />
        <input v-model="form.tags" placeholder="标签，使用英文逗号分隔，例如 减脂打卡,晚间跑步" />

        <div class="upload-panel">
          <div class="upload-grid">
            <div class="preview-tile" v-for="(image, index) in form.images" :key="image">
              <img :src="image" alt="post image" />
              <button class="remove-image" @click="removeImage(index)">×</button>
            </div>
            <label class="upload-tile" for="post-image-input" v-if="form.images.length < 9">
              <span>＋</span>
            </label>
          </div>
          <input id="post-image-input" type="file" accept="image/*" multiple hidden @change="handleImageUpload" />
          <p class="muted">参考朋友圈样式，最多上传 9 张图片</p>
        </div>

        <button class="primary-btn" :disabled="submitting" @click="publishPost">{{ submitting ? '发布中...' : '发布' }}</button>
      </section>

      <ToastMessage :show="!!toast" :message="toast" />
    </div>
  </AppShell>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import AppShell from '@/components/AppShell.vue'
import ToastMessage from '@/components/ToastMessage.vue'

const router = useRouter()
const toast = ref('')
const submitting = ref(false)
const form = reactive({ content: '', tags: '', images: [] })
const flash = (msg) => { toast.value = msg; setTimeout(() => { toast.value = '' }, 2200) }
const handleImageUpload = async (event) => {
  const files = Array.from(event.target.files || []).slice(0, 9 - form.images.length)
  for (const file of files) {
    const payload = new FormData()
    payload.append('image', file)
    const { data } = await api.post('/api/community/posts/upload-image/', payload, { headers: { 'Content-Type': 'multipart/form-data' } })
    form.images.push(data.url)
  }
  event.target.value = ''
}
const removeImage = (index) => { form.images.splice(index, 1) }
const publishPost = async () => {
  if (!form.content.trim()) return flash('请输入动态内容')
  submitting.value = true
  try {
    await api.post('/api/community/posts/', { content: form.content, tags: form.tags ? form.tags.split(',').map((item) => item.trim()).filter(Boolean) : [], images: form.images })
    flash('发布成功')
    setTimeout(() => router.replace('/community'), 500)
  } catch (error) {
    flash(error.response?.data?.message || '发布失败')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.nav-back{border:none;background:transparent;display:inline-flex;align-items:center;gap:4px;color:#2f3b4b;padding:0}.nav-back span{font-size:1.6rem;line-height:1}.nav-back em{font-style:normal;font-size:.92rem}.compact-panel,.form-card{padding:16px;background:#fff}.header-card{display:flex;align-items:center;gap:12px}.header-card h2{margin:0 0 4px}.form-card{display:grid;gap:14px}
.upload-panel{display:grid;gap:12px}.upload-grid{display:grid;grid-template-columns:repeat(2,minmax(0,180px));gap:16px}.preview-tile,.upload-tile{position:relative;width:180px;aspect-ratio:1/1;border-radius:6px;overflow:hidden;background:#f6f7f9}.preview-tile img{width:100%;height:100%;object-fit:cover}.upload-tile{display:grid;place-items:center;border:1px solid #eceff3;color:#737b86;cursor:pointer}.upload-tile span{font-size:4rem;font-weight:300;line-height:1}.remove-image{position:absolute;right:8px;top:8px;width:28px;height:28px;border:none;border-radius:999px;background:rgba(0,0,0,.58);color:#fff}
@media (max-width:720px){.upload-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.preview-tile,.upload-tile{width:100%}}
</style>
