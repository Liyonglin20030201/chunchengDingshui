import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getCart, addToCart, updateCartItem, removeFromCart, clearCart } from '@/api/cart'
import { ElMessage } from 'element-plus'

export const useCartStore = defineStore('cart', () => {
  const cartItems = ref([])
  const selectedItems = ref([])

  const totalCount = computed(() => {
    return cartItems.value.reduce((sum, item) => sum + item.quantity, 0)
  })

  const totalPrice = computed(() => {
    return cartItems.value
      .filter(item => selectedItems.value.includes(item.id))
      .reduce((sum, item) => sum + item.product.price * item.quantity, 0)
  })

  const selectedCount = computed(() => {
    return selectedItems.value.length
  })

  const isAllSelected = computed(() => {
    if (cartItems.value.length === 0) return false
    return cartItems.value.every(item => selectedItems.value.includes(item.id))
  })

  const setSelectedItems = (items) => {
    selectedItems.value = items
  }

  const toggleSelectAll = () => {
    if (isAllSelected.value) {
      selectedItems.value = []
    } else {
      selectedItems.value = cartItems.value.map(item => item.id)
    }
  }

  const toggleSelectItem = (itemId) => {
    const index = selectedItems.value.indexOf(itemId)
    if (index > -1) {
      selectedItems.value.splice(index, 1)
    } else {
      selectedItems.value.push(itemId)
    }
  }

  const fetchCart = async () => {
    try {
      const response = await getCart()
      cartItems.value = response.items || []
      if (selectedItems.value.length === 0 && cartItems.value.length > 0) {
        selectedItems.value = cartItems.value.map(item => item.id)
      }
    } catch (error) {
      console.error('获取购物车失败:', error)
    }
  }

  const handleAddToCart = async (productId, quantity = 1) => {
    try {
      await addToCart(productId, quantity)
      ElMessage.success('已添加到购物车')
      await fetchCart()
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '添加失败')
      return false
    }
  }

  const handleUpdateQuantity = async (itemId, quantity) => {
    try {
      await updateCartItem(itemId, quantity)
      await fetchCart()
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
      return false
    }
  }

  const handleRemoveItem = async (itemId) => {
    try {
      await removeFromCart(itemId)
      const index = selectedItems.value.indexOf(itemId)
      if (index > -1) {
        selectedItems.value.splice(index, 1)
      }
      ElMessage.success('已移除')
      await fetchCart()
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '移除失败')
      return false
    }
  }

  const handleClearCart = async () => {
    try {
      await clearCart()
      cartItems.value = []
      selectedItems.value = []
      ElMessage.success('购物车已清空')
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '清空失败')
      return false
    }
  }

  const getSelectedCartItems = () => {
    return cartItems.value.filter(item => selectedItems.value.includes(item.id))
  }

  return {
    cartItems,
    selectedItems,
    totalCount,
    totalPrice,
    selectedCount,
    isAllSelected,
    setSelectedItems,
    toggleSelectAll,
    toggleSelectItem,
    fetchCart,
    handleAddToCart,
    handleUpdateQuantity,
    handleRemoveItem,
    handleClearCart,
    getSelectedCartItems
  }
})
