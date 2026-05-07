import request from '@/utils/request'

export const getBodyData = (params) => {
  return request.get('/data/body/', { params })
}

export const addBodyData = (data) => {
  return request.post('/data/body/', data)
}

export const getDataTrend = (type) => {
  return request.get(`/data/trend/${type}/`)
}
