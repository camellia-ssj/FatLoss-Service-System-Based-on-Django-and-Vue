import request from '@/utils/request'

export const getPosts = (params) => {
  return request.get('/community/posts/', { params })
}

export const getPostDetail = (id) => {
  return request.get(`/community/posts/${id}/`)
}

export const createPost = (data) => {
  return request.post('/community/posts/', data)
}

export const likePost = (id) => {
  return request.post(`/community/posts/${id}/like/`)
}

export const addComment = (postId, data) => {
  return request.post(`/community/posts/${postId}/comments/`, data)
}
