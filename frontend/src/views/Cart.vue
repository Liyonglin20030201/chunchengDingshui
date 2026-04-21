<template>
  <div class="cart-page">
    <div class="cart-container">
      <h2 class="page-title">
        <el-icon :size="24"><ShoppingCart /></el-icon>
        我的购物车
        <span class="item-count" v-if="cart.items && cart.items.length > 0">(共{{ cart.total_count }}件商品)</span>
      </h2>
      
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
            :class="{ 'updating': updatingItems.includes(item.id) }"
          >
            <div class="item-select">
              <el-checkbox
                v-model="item.selected"
                @change="handleSelectItem(item)"
                :disabled="updatingItems.includes(item.id)"
              />
            </div>
            
            <div class="item-info" @click="goToProduct(item.product_id)">
              <div class="item-image">
                <img 
                  :src="item.product_image || getProductPlaceholder(item.product_id)" 
                  :alt="item.product_name"
                  @error="handleImageError($event)"
                />
              </div>
              <div class="item-detail">
                <div class="item-name">{{ item.product_name }}</div>
                <div class="item-meta">
                  <el-tag v-if="item.is_hot" type="danger" size="small">热卖</el-tag>
                  <el-tag v-else-if="item.is_new" type="success" size="small">新品</el-tag>
                </div>
              </div>
            </div>
            
            <div class="item-price">
              <span class="price">¥{{ item.price }}</span>
              <span v-if="item.original_price && item.original_price > item.price" class="original-price">
                ¥{{ item.original_price }}
              </span>
            </div>
            
            <div class="item-quantity">
              <el-input-number
                v-model="item.quantity"
                :min="1"
                :max="999"
                size="small"
                :disabled="updatingItems.includes(item.id)"
                @change="handleQuantityChange(item)"
              />
              <div v-if="updatingItems.includes(item.id)" class="updating-tip">
                <el-icon class="loading-icon"><Loading /></el-icon>
              </div>
            </div>
            
            <div class="item-subtotal">
              <span class="subtotal">¥{{ (item.price * item.quantity).toFixed(2) }}</span>
            </div>
            
            <div class="item-action">
              <el-button 
                type="danger" 
                text 
                @click="handleRemoveItem(item)"
                :loading="updatingItems.includes(item.id)"
              >
                删除
              </el-button>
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
            <el-button 
              type="text" 
              @click="handleClearSelected" 
              v-if="selectedCount > 0"
            >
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
                <span class="summary-value">{{ selectedCount }}件</span>
              </div>
              <div class="summary-row">
                <span class="summary-label">商品总价：</span>
                <span class="summary-value price">¥{{ selectedAmount.toFixed(2) }}</span>
              </div>
              <div class="summary-row delivery-info" v-if="selectedAmount > 0">
                <span class="summary-label">运费：</span>
                <span class="summary-value" :class="{ 'free': selectedAmount >= FREE_DELIVERY_THRESHOLD }">
                  {{ selectedAmount >= FREE_DELIVERY_THRESHOLD ? '免运费' : '¥' + DELIVERY_FEE.toFixed(2) }}
                </span>
              </div>
              <div class="summary-row total" v-if="selectedAmount > 0">
                <span class="summary-label">合计：</span>
                <span class="summary-value price">
                  ¥{{ (selectedAmount + (selectedAmount >= FREE_DELIVERY_THRESHOLD ? 0 : DELIVERY_FEE)).toFixed(2) }}
                </span>
              </div>
              <div class="summary-row discount-tip" v-if="selectedAmount > 0 && selectedAmount < FREE_DELIVERY_THRESHOLD">
                <el-icon :size="16" color="#e6a23c"><InfoFilled /></el-icon>
                <span>再购 <span class="need-amount">¥{{ (FREE_DELIVERY_THRESHOLD - selectedAmount).toFixed(2) }}</span> 即可免运费</span>
              </div>
            </div>
            
            <div class="action-buttons">
              <router-link to="/products">
                <el-button size="large">
                  <el-icon><Back /></el-icon>
                  继续购物
                </el-button>
              </router-link>
              <el-button
                type="primary"
                size="large"
                :disabled="selectedCount === 0"
                @click="handleCheckout"
              >
                去结算 ({{ selectedCount }})
              </el-button>
            </div>
          </div>
        </div>
      </template>
      
      <template v-else>
        <div class="empty-state">
          <div class="empty-illustration">
            <el-icon :size="120" color="#c0c4cc"><ShoppingCart /></el-icon>
          </div>
          <h3 class="empty-title">购物车是空的</h3>
          <p class="empty-desc">快去挑选心仪的商品吧！</p>
          <div class="empty-actions">
            <router-link to="/products">
              <el-button type="primary" size="large">
                <el-icon><Plus /></el-icon>
                去逛逛
              </el-button>
            </router-link>
          </div>
          <div class="recommend-section" v-if="hotProducts.length > 0">
            <h4 class="recommend-title">热门推荐</h4>
            <div class="recommend-grid">
              <div 
                v-for="product in hotProducts.slice(0, 4)" 
                :key="product.id" 
                class="recommend-item"
                @click="goToProduct(product.id)"
              >
                <div class="recommend-image">
                  <img 
                    :src="product.image || getProductPlaceholder(product.id)" 
                    :alt="product.name"
                  />
                </div>
                <div class="recommend-info">
                  <div class="recommend-name">{{ product.name }}</div>
                  <div class="recommend-price">¥{{ product.price }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useCartStore } from '@/stores/cart'
import { updateCartItem, removeCartItem, clearCart, getProducts } from '@/api/cart'
import { getProducts as getProductList } from '@/api/products'

const router = useRouter()
const cartStore = useCartStore()

const FREE_DELIVERY_THRESHOLD = 50.0
const DELIVERY_FEE = 5.0
const DEBOUNCE_DELAY = 500

const cart = ref({
  items: [] as any[],
  total_count: 0,
  total_amount: 0,
  selected_count: 0,
  selected_amount: 0
})

const updatingItems = ref<number[]>([])
const hotProducts = ref<any[]>([])
const debounceTimers = ref<Record<number, ReturnType<typeof setTimeout>>>({})

const selectedCount = computed(() => {
  return cart.value.items
    .filter((item: any) => item.selected)
    .reduce((sum: number, item: any) => sum + item.quantity, 0)
})

const selectedAmount = computed(() => {
  return cart.value.items
    .filter((item: any) => item.selected)
    .reduce((sum: number, item: any) => sum + item.price * item.quantity, 0)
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

const getProductPlaceholder = (productId: number) => {
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=water%20bottle%20mineral%20water%20drink%20product&image_size=square`
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  if (img && !img.dataset.errored) {
    img.dataset.errored = 'true'
    img.src = getProductPlaceholder(Date.now())
  }
}

const fetchCart = async () => {
  try {
    await cartStore.fetchCart()
    cart.value = {
      items: [...(cartStore.cartItems || [])],
      total_count: cartStore.totalCount || 0,
      total_amount: cartStore.totalPrice || 0,
      selected_count: cartStore.selectedCount || 0,
      selected_amount: 0
    }
    updateCartSummary()
  } catch (error: any) {
    console.error('获取购物车失败:', error)
    ElMessage.error(error.message || '获取购物车数据失败，请刷新页面重试')
  }
}

const fetchHotProducts = async () => {
  try {
    const res = await getProductList({ is_hot: true, page_size: 4 })
    hotProducts.value = res.products || []
  } catch (error: any) {
    console.error('获取热门商品失败:', error)
  }
}

const updateCartSummary = () => {
  const selected = cart.value.items.filter((item: any) => item.selected)
  cart.value.selected_count = selected.reduce((sum: number, item: any) => sum + item.quantity, 0)
  cart.value.selected_amount = selected.reduce((sum: number, item: any) => sum + item.price * item.quantity, 0)
}

const handleSelectItem = (item: any) => {
  updateCartSummary()
}

const handleSelectAll = (val: boolean) => {
  updateCartSummary()
}

const handleQuantityChange = async (item: any) => {
  if (item.quantity < 1) {
    item.quantity = 1
    return
  }
  
  if (debounceTimers.value[item.id]) {
    clearTimeout(debounceTimers.value[item.id])
  }
  
  updateCartSummary()
  
  debounceTimers.value[item.id] = setTimeout(async () => {
    if (updatingItems.value.includes(item.id)) return
    
    updatingItems.value.push(item.id)
    
    try {
      await updateCartItem(item.id, { quantity: item.quantity, selected: item.selected })
    } catch (error: any) {
      console.error('更新购物车数量失败:', error)
      ElMessage.error(error.message || '更新数量失败，请重试')
    } finally {
      const index = updatingItems.value.indexOf(item.id)
      if (index > -1) {
        updatingItems.value.splice(index, 1)
      }
    }
  }, DEBOUNCE_DELAY)
}

const handleRemoveItem = async (item: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    updatingItems.value.push(item.id)
    
    await removeCartItem(item.id)
    
    const index = cart.value.items.findIndex((i: any) => i.id === item.id)
    if (index > -1) {
      cart.value.items.splice(index, 1)
    }
    
    updateCartSummary()
    ElMessage.success('已删除')
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除购物车项失败:', error)
      ElMessage.error(error.message || '删除失败，请重试')
    }
  } finally {
    const idx = updatingItems.value.indexOf(item.id)
    if (idx > -1) {
      updatingItems.value.splice(idx, 1)
    }
  }
}

const handleClearSelected = async () => {
  if (selectedCount.value === 0) {
    ElMessage.warning('请先选择要删除的商品')
    return
  }
  
  try {
    await ElMessageBox.confirm('确定要删除选中的商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const selectedItems = cart.value.items.filter((item: any) => item.selected)
    
    for (const item of selectedItems) {
      updatingItems.value.push(item.id)
      try {
        await removeCartItem(item.id)
      } catch (error: any) {
        console.error(`删除商品 ${item.id} 失败:`, error)
      }
      const idx = updatingItems.value.indexOf(item.id)
      if (idx > -1) {
        updatingItems.value.splice(idx, 1)
      }
    }
    
    cart.value.items = cart.value.items.filter((item: any) => !item.selected)
    updateCartSummary()
    ElMessage.success('已删除选中商品')
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除购物车项失败:', error)
      ElMessage.error(error.message || '删除失败，请重试')
    }
  }
}

const handleClearCart = async () => {
  if (cart.value.items.length === 0) {
    ElMessage.warning('购物车已经是空的了')
    return
  }
  
  try {
    await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await clearCart()
    cart.value.items = []
    cart.value.total_count = 0
    cart.value.total_amount = 0
    updateCartSummary()
    ElMessage.success('购物车已清空')
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('清空购物车失败:', error)
      ElMessage.error(error.message || '清空失败，请重试')
    }
  }
}

const handleCheckout = () => {
  if (selectedCount.value === 0) {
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
  fetchHotProducts()
})
</script>

<style lang="scss" scoped>
.cart-page {
  max-width: 1200px;
  margin: 0 auto;
}

.cart-container {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.page-title {
  font-size: 22px;
  color: #303133;
  margin: 0 0 24px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  
  .item-count {
    font-size: 14px;
    color: #909399;
    font-weight: normal;
  }
}

.cart-header {
  display: grid;
  grid-template-columns: 50px 1fr 100px 140px 120px 80px;
  align-items: center;
  padding: 16px 20px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 14px;
  color: #606266;
  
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
  padding: 16px 20px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 12px;
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    border-color: #dcdfe6;
  }
  
  &.updating {
    opacity: 0.7;
    background: #fafafa;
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
      grid-column: 2 / 3;
    }
    
    .item-price {
      grid-row: 2 / 3;
      grid-column: 2 / 3;
    }
    
    .item-quantity {
      grid-row: 3 / 4;
      grid-column: 2 / 3;
      justify-content: flex-start;
    }
    
    .item-subtotal {
      grid-row: 4 / 5;
      grid-column: 2 / 3;
    }
    
    .item-action {
      grid-row: 5 / 6;
      grid-column: 2 / 3;
      justify-content: flex-start;
    }
  }
}

.item-select {
  display: flex;
  justify-content: center;
}

.item-info {
  display: flex;
  gap: 16px;
  cursor: pointer;
  
  .item-image {
    width: 80px;
    height: 80px;
    flex-shrink: 0;
    border: 1px solid #ebeef5;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    background: #fafafa;
    
    img {
      max-width: 100%;
      max-height: 100%;
      object-fit: cover;
    }
  }
  
  .item-detail {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 8px;
    
    .item-name {
      font-size: 15px;
      color: #303133;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    
    .item-meta {
      display: flex;
      gap: 8px;
    }
  }
}

.item-price {
  display: flex;
  flex-direction: column;
  gap: 4px;
  
  .price {
    font-size: 16px;
    color: #f56c6c;
    font-weight: 500;
  }
  
  .original-price {
    font-size: 13px;
    color: #c0c4cc;
    text-decoration: line-through;
  }
}

.item-quantity {
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  
  .updating-tip {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 4px;
    
    .loading-icon {
      animation: spin 1s linear infinite;
      color: #409EFF;
    }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.item-subtotal {
  display: flex;
  justify-content: center;
  
  .subtotal {
    font-size: 18px;
    font-weight: bold;
    color: #f56c6c;
  }
}

.item-action {
  display: flex;
  justify-content: center;
}

.cart-footer {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
  background: #fafafa;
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
  flex-direction: column;
  align-items: flex-end;
  gap: 16px;
  
  @media (max-width: 768px) {
    align-items: stretch;
    
    .action-buttons {
      width: 100%;
      flex-direction: row-reverse;
      
      .el-button {
        flex: 1;
      }
    }
  }
}

.cart-summary {
  background: #fff;
  padding: 16px 20px;
  border-radius: 8px;
  min-width: 280px;
  
  .summary-row {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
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
        font-weight: 500;
      }
    }
    
    &.total {
      padding-top: 10px;
      border-top: 1px solid #ebeef5;
      margin-top: 10px;
      
      .summary-label {
        font-size: 16px;
        font-weight: 500;
      }
    }
    
    &.discount-tip {
      justify-content: flex-start;
      padding: 8px 12px;
      background: #fdf6ec;
      border-radius: 4px;
      margin-top: 8px;
      
      .need-amount {
        color: #f56c6c;
        font-weight: bold;
      }
    }
  }
}

.action-buttons {
  display: flex;
  gap: 12px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  
  .empty-illustration {
    margin-bottom: 24px;
    opacity: 0.5;
  }
  
  .empty-title {
    font-size: 20px;
    color: #606266;
    margin: 0 0 8px 0;
  }
  
  .empty-desc {
    color: #909399;
    margin: 0 0 24px 0;
    font-size: 14px;
  }
  
  .empty-actions {
    margin-bottom: 40px;
  }
  
  .recommend-section {
    padding-top: 32px;
    border-top: 1px solid #ebeef5;
    
    .recommend-title {
      font-size: 16px;
      color: #303133;
      margin: 0 0 20px 0;
      text-align: left;
    }
    
    .recommend-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 20px;
      
      @media (max-width: 768px) {
        grid-template-columns: repeat(2, 1fr);
      }
      
      @media (max-width: 480px) {
        grid-template-columns: 1fr;
      }
    }
    
    .recommend-item {
      background: #fff;
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      overflow: hidden;
      cursor: pointer;
      transition: all 0.3s;
      
      &:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
      }
      
      .recommend-image {
        height: 120px;
        background: #fafafa;
        display: flex;
        align-items: center;
        justify-content: center;
        
        img {
          max-width: 100%;
          max-height: 100%;
          object-fit: cover;
        }
      }
      
      .recommend-info {
        padding: 12px;
        
        .recommend-name {
          font-size: 13px;
          color: #303133;
          margin: 0 0 8px 0;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        
        .recommend-price {
          font-size: 16px;
          color: #f56c6c;
          font-weight: bold;
        }
      }
    }
  }
}
</style>
