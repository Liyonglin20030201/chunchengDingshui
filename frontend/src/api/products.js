import api from './index'

export const getProducts = (params = {}) => {
  return api.get('/products/', { params })
}

export const getProduct = (id) => {
  return api.get(`/products/${id}`)
}

export const getCategories = () => {
  return api.get('/products/categories/')
}

export const getBanners = () => {
  return api.get('/banners/')
}

export const getAnnouncements = () => {
  return api.get('/announcements/')
}
