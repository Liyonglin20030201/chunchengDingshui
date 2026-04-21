<template>
  <div class="cart-page">
    <div class="cart-container">
      <h2 class="page-title">我的购物车</h2>
      
      <template v-if="cart.items && cart.items.length > 0">
        <div class="cart-header">
          <el-checkbox
            v-model="isAllSelected"
            @change="handleSelectAll"
          >
            全选
          </el-checkbox>
          <span class="header-item">商品信息</span>
          <span class="header-price">单价</span>
          <span class="header-quantity">数量</span>
          <span class="header-subtotal">小计</span>
          <span class="header-action">操作</span>
        </div>
        
        <div class="cart-items">
          <div 
            v-for="item in cart.items" 
            :key="item.id" 
            class="cart-item"
          >
            <div class="item-select">
              <el-checkbox
                v-model="item.selected"
                @change="handleSelectItem(item)"
              />
            </div>
            
            <div class="item-info" @click="goToProduct(item.product_id)">
              <div class="item-image">
                <img :src="item.product_image || 'https://picsum.photos/100/100?random=' + item.id'" :alt="item.product_name" />
              </div>
              <div class="item-name">{{ item.product_name }}</div>
            </div>
            
            <div class="item-price">¥{{ item.price }}</div>
            
            <div class="item-quantity">
              <el-input-number
                v-model="item.quantity"
                :min="1"
                :max="999"
                size="small"
                @change="handleQuantityChange(item)"
              />
            </div>
            
            <div class="item-subtotal">¥{{ (item.price * item.quantity).toFixed(2) }}</div>
            
            <div class="item-action">
              <el-button type="danger" text @click="handleRemoveItem(item)">删除</el-button>
            </div>
          </div>
        </div>
        
        <div class="cart-footer">
          <div class="footer-left">
            <el-checkbox
              v-model="isAllSelected"
              @change="handleSelectAll"
            >
              全选
            </el-checkbox>
            <el-button type="text" @click="handleClearSelected" v-if="selectedItems.length > 0">
              删除选中
            </el-button>
            <el-button type="text" @click="handleClearCart">
              清空购物车
            </el-button>
          </div>
          
          <div class="footer-right">
            <div class="cart-summary">
              <div class="summary-row">
                <span class="summary-label">已选商品：</span>
                <span class="summary-value">{{ cart.selected_count }}件</span>
              </div>
              <div class="summary-row">
                <span class="summary-label">商品总价：</span>
                <span class="summary-value price">¥{{ cart.selected_amount.toFixed(2) }}</span>
              </div>
              <div class="summary-row delivery-info" v-if="cart.selected_amount > 0">
                <span class="summary-label">运费：</span>
                <span class="summary-value" :class="{ 'free': cart.selected_amount >= FREE_DELIVERY_THRESHOLD }">
                  {{ cart.selected_amount >= FREE_DELIVERY_THRESHOLD ? '免运费' : '¥' + DELIVERY_FEE.toFixed(2) }}
                </span>
              </div>
              <div class="summary-row total">
                <span class="summary-label">合计：</span>
                <span class="summary-value price">
                  ¥{{ (cart.selected_amount + (cart.selected_amount >= FREE_DELIVERY_THRESHOLD ? 0 : DELIVERY_FEE)).toFixed(2) }}
                </span>
              </div>
            </div>
            
            <el-button
              type="primary"
              size="large"
              :disabled="selectedItems.length === 0"
              @click="handleCheckout"
            >
              去结算 ({{ cart.selected_count }})
            </el-button>
          </div>
        </div>
      </template>
      
      <template v-else>
        <el-empty description="购物车是空的">
          <el-button type="primary" @click="router.push('/products')">去逛逛</el-button>
        </el-empty>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useCartStore } from '@/stores/cart'
import { updateCartItem, removeCartItem, clearCart } from '@/api/cart'

const router = useRouter()
const cartStore = useCartStore()

const FREE_DELIVERY_THRESHOLD = 50.0
const DELIVERY_FEE = 5.0

const cart = ref({
  items: [] as any[],
  total_count: 0,
  total_amount: 0,
  selected_count: 0,
  selected_amount: 0
})

const selectedItems = computed(() => {
  return cart.value.items.filter((item: any) => item.selected)
})

const isAllSelected = computed({
  get: () => cart.value.items.length > 0 && cart.value.items.every((item: any) => item.selected),
  set: (val: boolean) => {
    cart.value.items.forEach((item: any) => {
      item.selected = val
    })
    updateCartSummary()
  }
})

const fetchCart = async () => {
  await cartStore.fetchCart()
  cart.value = {
    items: [...(cartStore.cart.items || [])],
    total_count: cartStore.cart.total_count || 0,
    total_amount: cartStore.cart.total_amount || 0,
    selected_count: cartStore.cart.selected_count || 0,
    selected_amount: cartStore.cart.selected_amount || 0
  }
}

const updateCartSummary = () => {
  const selected = cart.value.items.filter((item: any) => item.selected)
  cart.value.selected_count = selected.reduce((sum: number, item: any) => sum + item.quantity, 0)
  cart.value.selected_amount = selected.reduce((sum: number, item: any) => sum + (item.price * item.quantity), 0)
}

const handleSelectItem = (item: any) => {
  updateCartSummary()
}

const handleSelectAll = (val: boolean) => {
  updateCartSummary()
}

const handleQuantityChange = async (item: any) => {
  try {
    await updateCartItem(item.id, { quantity: item.quantity, selected: item.selected })
    await fetchCart()
    ElMessage.success('已更新')
  } catch (error) {
    console.error('更新购物车失败:', error)
  }
}

const handleRemoveItem = async (item: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await removeCartItem(item.id)
    await fetchCart()
    ElMessage.success('已删除')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除购物车项失败:', error)
    }
  }
}

const handleClearSelected = async () => {
  try {
    await ElMessageBox.confirm('确定要删除选中的商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    for (const item of selectedItems.value) {
      await removeCartItem(item.id)
    }
    await fetchCart()
    ElMessage.success('已删除')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除购物车项失败:', error)
    }
  }
}

const handleClearCart = async () => {
  try {
    await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await clearCart()
    await fetchCart()
    ElMessage.success('购物车已清空')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清空购物车失败:', error)
    }
  }
}

const handleCheckout = () => {
  if (selectedItems.value.length === 0) {
    ElMessage.warning('请选择要购买的商品')
    return
  }
  router.push('/checkout')
}

const goToProduct = (productId: number) => {
  router.push(`/products/${productId}`)
}

onMounted(() => {
  fetchCart()
})
</script>

<style lang="scss" scoped>
.cart-page {
  max-width: 1200px;
  margin: 0 auto;
}

.cart-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.page-title {
  font-size: 24px;
  color: #303133;
  margin: 0 0 20px 0;
}

.cart-header {
  display: grid;
  grid-template-columns: 50px 1fr 100px 140px 120px 80px;
  align-items: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 12px;
  font-size: 14px;
  color: #909399;
  
  @media (max-width: 768px) {
    display: none;
  }
}

.cart-items {
  margin-bottom: 20px;
}

.cart-item {
  display: grid;
  grid-template-columns: 50px 1fr 100px 140px 120px 80px;
  align-items: center;
  padding: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 12px;
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }
  
  @media (max-width: 768px) {
    grid-template-columns: 40px 1fr;
    grid-template-rows: auto auto auto;
    gap: 12px;
    
    .item-select {
      grid-row: 1 / 2;
    }
    
    .item-info {
      grid-row: 1 / 2;
    }
    
    .item-price {
      grid-row: 2 / 3;
      grid-column: 2 / 3;
    }
    
    .item-quantity {
      grid-row: 3 / 4;
      grid-column: 2 / 3;
    }
    
    .item-subtotal {
      grid-row: 4 / 5;
      grid-column: 2 / 3;
    }
    
    .item-action {
      grid-row: 5 / 6;
      grid-column: 2 / 3;
    }
  }
}

.item-select {
  display: flex;
  justify-content: center;
}

.item-info {
  display: flex;
  gap: 12px;
  cursor: pointer;
  
  .item-image {
    width: 80px;
    height: 80px;
    flex-shrink: 0;
    border: 1px solid #e4e7ed;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    img {
      max-width: 100%;
      max-height: 100%;
      object-fit: cover;
    }
  }
  
  .item-name {
    font-size: 14px;
    color: #303133;
    line-height: 1.5;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
}

.item-price {
  font-size: 14px;
  color: #606266;
  
  @media (max-width: 768px) {
    color: #909399;
    text-decoration: line-through;
  }
}

.item-quantity {
  display: flex;
  justify-content: center;
}

.item-subtotal {
  font-size: 16px;
  font-weight: bold;
  color: #f56c6c;
}

.item-action {
  display: flex;
  justify-content: center;
}

.cart-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  position: sticky;
  bottom: 0;
  z-index: 10;
  
  @media (max-width: 768px) {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 24px;
  
  @media (max-width: 768px) {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
    
    .el-button {
      width: 100%;
    }
  }
}

.cart-summary {
  display: flex;
  flex-direction: column;
  gap: 8px;
  
  .summary-row {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
    
    .summary-label {
      color: #606266;
      font-size: 14px;
    }
    
    .summary-value {
      font-size: 14px;
      color: #303133;
      
      &.price {
        font-size: 18px;
        font-weight: bold;
        color: #f56c6c;
      }
      
      &.free {
        color: #67c23a;
      }
    }
    
    &.total {
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid #e4e7ed;
      
      .summary-label {
        font-size: 16px;
      }
    }
  }
}

.delivery-info {
  font-size: 12px;
  color: #909399;
}
</style>
