import api from './index'

export const getStores = () => {
  return api.get('/stores/')
}

export const getStore = (id) => {
  return api.get(`/stores/${id}/`)
}
