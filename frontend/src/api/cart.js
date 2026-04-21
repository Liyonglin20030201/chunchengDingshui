import api from './index'

export const getCart = () => {
  return api.get('/cart/')
}

export const addToCart = (productId, quantity = 1) => {
  return api.post('/cart/add/', { product_id: productId, quantity })
}

export const updateCartItem = (itemId, quantity) => {
  return api.put(`/cart/${itemId}/`, { quantity })
}

export const removeFromCart = (itemId) => {
  return api.delete(`/cart/${itemId}/`)
}

export const clearCart = () => {
  return api.delete('/cart/clear/')
}

export const getCartSummary = () => {
  return api.get('/cart/summary/')
}
