import api from './index'

export const getOrders = (params = {}) => {
  return api.get('/orders/', { params })
}

export const getOrder = (id) => {
  return api.get(`/orders/${id}/`)
}

export const getOrderByNo = (orderNo) => {
  return api.get(`/orders/by_no/${orderNo}/`)
}

export const createOrder = (data) => {
  return api.post('/orders/', data)
}

export const payOrder = (orderId, paymentMethod) => {
  return api.post(`/orders/${orderId}/pay/`, { payment_method: paymentMethod })
}

export const cancelOrder = (orderId) => {
  return api.post(`/orders/${orderId}/cancel/`)
}

export const confirmReceipt = (orderId) => {
  return api.post(`/orders/${orderId}/confirm/`)
}
