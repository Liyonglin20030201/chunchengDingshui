<template>
  <div class="checkout-page">
    <div class="checkout-container">
      <h2 class="page-title">确认订单</h2>
      
      <div class="checkout-content">
        <div class="checkout-left">
          <div class="section">
            <div class="section-header">
              <h3>配送方式</h3>
            </div>
            <div class="delivery-options">
              <div 
                class="delivery-option"
                :class="{ active: orderForm.delivery_type === 'delivery' }"
                @click="orderForm.delivery_type = 'delivery'"
              >
                <div class="option-icon">
                  <el-icon :size="32"><Van /></el-icon>
                </div>
                <div class="option-info">
                  <h4>送货上门</h4>
                  <p>配送员送货到家</p>
                </div>
                <el-radio :model-value="orderForm.delivery_type" value="delivery" />
              </div>
              
              <div 
                class="delivery-option"
                :class="{ active: orderForm.delivery_type === 'pickup' }"
                @click="orderForm.delivery_type = 'pickup'"
              >
                <div class="option-icon">
                  <el-icon :size="32"><OfficeBuilding /></el-icon>
                </div>
                <div class="option-info">
                  <h4>到店自取</h4>
                  <p><span class="free-text">免运费</span></p>
                </div>
                <el-radio :model-value="orderForm.delivery_type" value="pickup" />
              </div>
            </div>
          </div>
          
          <div class="section" v-if="orderForm.delivery_type === 'delivery'">
            <div class="section-header">
              <h3>收货地址</h3>
              <router-link to="/addresses" class="manage-link">管理地址</router-link>
            </div>
            
            <div class="address-list">
              <div 
                v-for="addr in addresses" 
                :key="addr.id" 
                class="address-item"
                :class="{ selected: orderForm.address_id === addr.id }"
                @click="orderForm.address_id = addr.id"
              >
                <div class="address-info">
                  <div class="address-header">
                    <span class="name">{{ addr.name }}</span>
                    <span class="phone">{{ addr.phone }}</span>
                    <el-tag v-if="addr.is_default" type="primary" size="small">默认</el-tag>
                  </div>
                  <div class="address-detail">
                    {{ addr.province }} {{ addr.city }} {{ addr.district }} {{ addr.detail }}
                  </div>
                </div>
                <el-radio :model-value="orderForm.address_id" :value="addr.id" />
              </div>
              
              <div v-if="addresses.length === 0" class="empty-address">
                <el-empty description="暂无收货地址">
                  <router-link to="/addresses">
                    <el-button type="primary">添加地址</el-button>
                  </router-link>
                </el-empty>
              </div>
            </div>
          </div>
          
          <div class="section" v-if="orderForm.delivery_type === 'pickup'">
            <div class="section-header">
              <h3>选择门店</h3>
            </div>
            
            <div class="store-list">
              <div 
                v-for="store in stores" 
                :key="store.id" 
                class="store-item"
                :class="{ selected: orderForm.store_id === store.id }"
                @click="orderForm.store_id = store.id"
              >
                <div class="store-icon">
                  <el-icon :size="24" color="#409EFF"><Location /></el-icon>
                </div>
                <div class="store-info">
                  <h4>{{ store.name }}</h4>
                  <p><el-icon><Location /></el-icon> {{ store.address }}</p>
                  <p v-if="store.phone"><el-icon><Phone /></el-icon> {{ store.phone }}</p>
                  <p v-if="store.business_hours"><el-icon><Clock /></el-icon> {{ store.business_hours }}</p>
                </div>
                <el-radio :model-value="orderForm.store_id" :value="store.id" />
              </div>
            </div>
          </div>
          
          <div class="section">
            <div class="section-header">
              <h3>商品清单</h3>
            </div>
            
            <div class="product-list">
              <div v-for="item in selectedItems" :key="item.id" class="product-item">
                <div class="product-image">
                  <img :src="item.product_image || 'https://picsum.photos/80/80?random=' + item.id'" :alt="item.product_name" />
                </div>
                <div class="product-info">
                  <h4 class="product-name">{{ item.product_name }}</h4>
                  <div class="product-price">
                    <span>¥{{ item.price }}</span>
                    <span class="quantity">× {{ item.quantity }}</span>
                  </div>
                </div>
                <div class="product-subtotal">¥{{ (item.price * item.quantity).toFixed(2) }}</div>
              </div>
            </div>
          </div>
          
          <div class="section">
            <div class="section-header">
              <h3>备注</h3>
            </div>
            <el-input
              v-model="orderForm.remark"
              type="textarea"
              placeholder="选填，请输入其他要求..."
              :rows="3"
            />
          </div>
        </div>
        
        <div class="checkout-right">
          <div class="order-summary">
            <h3>订单汇总</h3>
            
            <div class="summary-items">
              <div class="summary-row">
                <span class="label">商品总价</span>
                <span class="value">¥{{ productAmount.toFixed(2) }}</span>
              </div>
              
              <div class="summary-row">
                <span class="label">运费</span>
                <span class="value" :class="{ free: deliveryFee === 0 }">
                  {{ deliveryFee === 0 ? '免运费' : '¥' + deliveryFee.toFixed(2) }}
                </span>
              </div>
              
              <div class="summary-row discount" v-if="orderForm.delivery_type === 'pickup'">
                <span class="label">优惠</span>
                <span class="value">-¥{{ originalDeliveryFee.toFixed(2) }}</span>
              </div>
            </div>
            
            <div class="summary-total">
              <span class="label">应付金额</span>
              <span class="value">¥{{ totalAmount.toFixed(2) }}</span>
            </div>
            
            <div class="payment-method">
              <h4>支付方式</h4>
              <div class="payment-options">
                <div 
                  class="payment-option"
                  :class="{ active: orderForm.payment_method === 'wechat' }"
                  @click="orderForm.payment_method = 'wechat'"
                >
                  <el-icon :size="24" color="#07C160"><ChatDotRound /></el-icon>
                  <span>微信支付</span>
                  <el-radio :model-value="orderForm.payment_method" value="wechat" />
                </div>
                <div 
                  class="payment-option"
                  :class="{ active: orderForm.payment_method === 'alipay' }"
                  @click="orderForm.payment_method = 'alipay'"
                >
                  <el-icon :size="24" color="#1677FF"><Wallet /></el-icon>
                  <span>支付宝</span>
                  <el-radio :model-value="orderForm.payment_method" value="alipay" />
                </div>
              </div>
            </div>
            
            <el-button
              type="primary"
              size="large"
              :loading="submitLoading"
              :disabled="!canSubmit"
              class="submit-btn"
              @click="handleSubmit"
            >
              提交订单
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useCartStore } from '@/stores/cart'
import { getAddresses } from '@/api/user'
import { getStores } from '@/api/products'
import { createOrder } from '@/api/orders'

const router = useRouter()
const cartStore = useCartStore()

const submitLoading = ref(false)
const addresses = ref([])
const stores = ref([])

const orderForm = reactive({
  delivery_type: 'delivery' as 'delivery' | 'pickup',
  address_id: null as number | null,
  store_id: null as number | null,
  payment_method: 'wechat' as 'wechat' | 'alipay',
  remark: ''
})

const FREE_DELIVERY_THRESHOLD = 50.0
const DELIVERY_FEE = 5.0

const selectedItems = computed(() => {
  return cartStore.cart.items?.filter((item: any) => item.selected) || []
})

const productAmount = computed(() => {
  return selectedItems.value.reduce((sum: number, item: any) => sum + (item.price * item.quantity), 0)
})

const originalDeliveryFee = computed(() => {
  if (orderForm.delivery_type === 'delivery') {
    return productAmount.value >= FREE_DELIVERY_THRESHOLD ? 0 : DELIVERY_FEE
  }
  return DELIVERY_FEE
})

const deliveryFee = computed(() => {
  if (orderForm.delivery_type === 'pickup') {
    return 0
  }
  return productAmount.value >= FREE_DELIVERY_THRESHOLD ? 0 : DELIVERY_FEE
})

const totalAmount = computed(() => {
  return productAmount.value + deliveryFee.value
})

const canSubmit = computed(() => {
  if (selectedItems.value.length === 0) return false
  if (orderForm.delivery_type === 'delivery' && !orderForm.address_id) return false
  if (orderForm.delivery_type === 'pickup' && !orderForm.store_id) return false
  return true
})

const fetchAddresses = async () => {
  try {
    const res = await getAddresses()
    addresses.value = res
    if (res.length > 0) {
      const defaultAddr = res.find((a: any) => a.is_default)
      orderForm.address_id = defaultAddr ? defaultAddr.id : res[0].id
    }
  } catch (error) {
    console.error('获取地址失败:', error)
  }
}

const fetchStores = async () => {
  try {
    const res = await getStores()
    stores.value = res
    if (res.length > 0) {
      orderForm.store_id = res[0].id
    }
  } catch (error) {
    console.error('获取门店失败:', error)
    stores.value = [
      { id: 1, name: '春城订水-五华店', address: '昆明市五华区人民中路168号', phone: '0871-68888881', business_hours: '8:00-20:00' },
      { id: 2, name: '春城订水-盘龙店', address: '昆明市盘龙区北京路898号', phone: '0871-68888882', business_hours: '8:00-20:00' }
    ]
    orderForm.store_id = 1
  }
}

const handleSubmit = async () => {
  if (!canSubmit.value) {
    if (orderForm.delivery_type === 'delivery' && !orderForm.address_id) {
      ElMessage.warning('请选择收货地址')
    } else if (orderForm.delivery_type === 'pickup' && !orderForm.store_id) {
      ElMessage.warning('请选择门店')
    }
    return
  }
  
  submitLoading.value = true
  try {
    const orderData: any = {
      delivery_type: orderForm.delivery_type,
      payment_method: orderForm.payment_method,
      remark: orderForm.remark
    }
    
    if (orderForm.delivery_type === 'delivery') {
      orderData.address_id = orderForm.address_id
    } else {
      orderData.store_id = orderForm.store_id
    }
    
    const res = await createOrder(orderData)
    ElMessage.success('订单创建成功')
    router.push(`/payment/${res.order_no}`)
  } catch (error) {
    console.error('创建订单失败:', error)
    ElMessage.error('创建订单失败')
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchAddresses()
  fetchStores()
  
  if (selectedItems.value.length === 0) {
    ElMessage.warning('请先选择要购买的商品')
    router.push('/cart')
  }
})
</script>

<style lang="scss" scoped>
.checkout-page {
  max-width: 1200px;
  margin: 0 auto;
}

.checkout-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.page-title {
  font-size: 24px;
  color: #303133;
  margin: 0 0 20px 0;
}

.checkout-content {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 24px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.checkout-left {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
  
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    
    h3 {
      margin: 0;
      font-size: 16px;
      color: #303133;
    }
    
    .manage-link {
      color: #409EFF;
      text-decoration: none;
      font-size: 14px;
      
      &:hover {
        text-decoration: underline;
      }
    }
  }
}

.delivery-options {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.delivery-option {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  
  &.active {
    border-color: #409EFF;
    background: #ecf5ff;
  }
  
  .option-icon {
    color: #409EFF;
  }
  
  .option-info {
    flex: 1;
    
    h4 {
      margin: 0 0 4px 0;
      font-size: 16px;
      color: #303133;
    }
    
    p {
      margin: 0;
      font-size: 13px;
      color: #909399;
      
      .free-text {
        color: #67c23a;
        font-weight: bold;
      }
    }
  }
}

.address-list,
.store-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.address-item,
.store-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  
  &.selected {
    border-color: #409EFF;
    background: #ecf5ff;
  }
  
  .address-info,
  .store-info {
    flex: 1;
    
    .address-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 8px;
      
      .name {
        font-weight: bold;
        color: #303133;
      }
      
      .phone {
        color: #606266;
      }
    }
    
    .address-detail,
    p {
      margin: 4px 0;
      font-size: 13px;
      color: #909399;
      display: flex;
      align-items: center;
      gap: 4px;
    }
    
    h4 {
      margin: 0 0 8px 0;
      font-size: 15px;
      color: #303133;
    }
  }
  
  .store-icon {
    background: #ecf5ff;
    padding: 8px;
    border-radius: 8px;
  }
}

.empty-address {
  text-align: center;
  padding: 20px;
}

.product-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  
  .product-image {
    width: 60px;
    height: 60px;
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
  
  .product-info {
    flex: 1;
    
    .product-name {
      margin: 0 0 8px 0;
      font-size: 14px;
      color: #303133;
    }
    
    .product-price {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: #f56c6c;
      
      .quantity {
        color: #909399;
      }
    }
  }
  
  .product-subtotal {
    font-size: 15px;
    font-weight: bold;
    color: #f56c6c;
  }
}

.checkout-right {
  .order-summary {
    position: sticky;
    top: 20px;
    background: #fff;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    padding: 20px;
    
    h3 {
      margin: 0 0 16px 0;
      font-size: 18px;
      color: #303133;
      padding-bottom: 12px;
      border-bottom: 1px solid #e4e7ed;
    }
    
    .summary-items {
      margin-bottom: 16px;
      
      .summary-row {
        display: flex;
        justify-content: space-between;
        margin-bottom: 12px;
        
        .label {
          color: #606266;
          font-size: 14px;
        }
        
        .value {
          color: #303133;
          font-size: 14px;
          
          &.free {
            color: #67c23a;
          }
        }
        
        &.discount {
          .value {
            color: #67c23a;
          }
        }
      }
    }
    
    .summary-total {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 16px;
      border-top: 1px solid #e4e7ed;
      margin-bottom: 20px;
      
      .label {
        font-size: 16px;
        color: #303133;
      }
      
      .value {
        font-size: 22px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
    
    .payment-method {
      margin-bottom: 20px;
      
      h4 {
        margin: 0 0 12px 0;
        font-size: 14px;
        color: #606266;
      }
      
      .payment-options {
        display: flex;
        flex-direction: column;
        gap: 10px;
        
        .payment-option {
          display: flex;
          align-items: center;
          gap: 12px;
          padding: 12px;
          border: 2px solid #e4e7ed;
          border-radius: 8px;
          cursor: pointer;
          transition: all 0.3s;
          
          &.active {
            border-color: #409EFF;
            background: #ecf5ff;
          }
          
          span {
            flex: 1;
            font-size: 14px;
            color: #303133;
          }
        }
      }
    }
    
    .submit-btn {
      width: 100%;
      padding: 14px;
      font-size: 16px;
    }
  }
}
</style>
