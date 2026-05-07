import request from '@/utils/request'

export const getVideos = (params) => {
  return request.get('/knowledge/videos/', { params })
}

export const getVideoDetail = (id) => {
  return request.get(`/knowledge/videos/${id}/`)
}

export const getArticles = (params) => {
  return request.get('/knowledge/articles/', { params })
}

export const getArticleDetail = (id) => {
  return request.get(`/knowledge/articles/${id}/`)
}
