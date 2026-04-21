import api from './index'

export const login = (phone, password) => {
  return api.post('/auth/login/', { phone, password })
}

export const register = (phone, password, username) => {
  return api.post('/auth/register/', { phone, password, username })
}

export const getUserInfo = () => {
  return api.get('/auth/me/')
}

export const updateUserInfo = (data) => {
  return api.put('/auth/me/', data)
}

export const getAddresses = () => {
  return api.get('/addresses/')
}

export const addAddress = (data) => {
  return api.post('/addresses/', data)
}

export const updateAddress = (id, data) => {
  return api.put(`/addresses/${id}/`, data)
}

export const deleteAddress = (id) => {
  return api.delete(`/addresses/${id}/`)
}

export const setDefaultAddress = (id) => {
  return api.post(`/addresses/${id}/set_default/`)
}
