import request from '@/utils/request'

export const getProducts = (params) => {
  return request.get('/shop/products/', { params })
}

export const getProductDetail = (id) => {
  return request.get(`/shop/products/${id}/`)
}

export const addToCart = (data) => {
  return request.post('/shop/cart/', data)
}

export const getCart = () => {
  return request.get('/shop/cart/')
}

export const createOrder = (data) => {
  return request.post('/shop/orders/', data)
}
