<template>
  <div class="order-detail-page">
    <div class="order-detail-container">
      <div class="detail-header">
        <el-button text type="primary" @click="router.go(-1)">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h2 class="page-title">订单详情</h2>
      </div>
      
      <div class="detail-content" v-if="order" v-loading="loading">
        <div class="status-section">
          <div class="status-icon">
            <el-icon :size="48" :color="getStatusColor(order.status)">
              <CircleCheck v-if="order.status === 'completed'" />
              <Promotion v-else-if="order.status === 'delivering'" />
              <Clock v-else-if="order.status === 'pending_delivery' || order.status === 'pending_pickup'" />
              <WarningFilled v-else-if="order.status === 'pending_payment'" />
              <CircleClose v-else />
            </el-icon>
          </div>
          <div class="status-info">
            <h3>{{ getOrderStatusText(order.status) }}</h3>
            <p v-if="order.status === 'pending_payment'">
              请在{{ getTimeLeft(order.created_at) }}内完成支付
            </p>
            <p v-else-if="order.status === 'pending_delivery'">
              商家已接单，正在准备配送
            </p>
            <p v-else-if="order.status === 'pending_pickup'">
              请前往门店自取
            </p>
            <p v-else-if="order.status === 'delivering'">
              配送员正在配送中
            </p>
            <p v-else-if="order.status === 'completed'">
              订单已完成，感谢您的购买
            </p>
          </div>
          <div class="status-actions">
            <router-link v-if="order.status === 'pending_payment'" :to="'/payment/' + order.order_no">
              <el-button type="primary">去支付</el-button>
            </router-link>
            <el-button
              v-if="['pending_delivery', 'pending_pickup', 'delivering'].includes(order.status)"
              type="success"
              @click="handleConfirm"
            >
              确认收货
            </el-button>
            <el-button
              v-if="order.status === 'pending_payment'"
              type="danger"
              text
              @click="handleCancel"
            >
              取消订单
            </el-button>
          </div>
        </div>
        
        <div class="info-section">
          <div class="section-title">配送信息</div>
          <div class="info-content">
            <div class="delivery-type">
              <el-tag :type="order.delivery_type === 'delivery' ? 'primary' : 'success'" size="large">
                {{ order.delivery_type === 'delivery' ? '送货上门' : '到店自取' }}
              </el-tag>
            </div>
            <div v-if="order.address" class="address-info">
              <div class="info-row">
                <span class="label">收货人：</span>
                <span>{{ order.address.name }}</span>
              </div>
              <div class="info-row">
                <span class="label">联系电话：</span>
                <span>{{ order.address.phone }}</span>
              </div>
              <div class="info-row">
                <span class="label">收货地址：</span>
                <span>
                  {{ order.address.province || '云南省' }} {{ order.address.city || '昆明市' }} 
                  {{ order.address.district || '' }} {{ order.address.detail }}
                </span>
              </div>
            </div>
            <div v-else-if="order.store" class="store-info">
              <div class="info-row">
                <span class="label">自取门店：</span>
                <span>{{ order.store.name }}</span>
              </div>
              <div class="info-row">
                <span class="label">门店地址：</span>
                <span>{{ order.store.address }}</span>
              </div>
              <div v-if="order.store.phone" class="info-row">
                <span class="label">联系电话：</span>
                <span>{{ order.store.phone }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="info-section">
          <div class="section-title">商品清单</div>
          <div class="items-content">
            <div 
              v-for="item in order.items" 
              :key="item.id" 
              class="order-item"
              @click="goToProduct(item.product_id)"
            >
              <div class="item-image">
                <img :src="item.product_image || 'https://picsum.photos/80/80?random=' + item.id" :alt="item.product_name" />
              </div>
              <div class="item-info">
                <h4 class="item-name">{{ item.product_name }}</h4>
                <div class="item-price">
                  <span>¥{{ item.price }}</span>
                  <span class="quantity">× {{ item.quantity }}</span>
                </div>
              </div>
              <div class="item-subtotal">¥{{ item.total_price.toFixed(2) }}</div>
            </div>
          </div>
        </div>
        
        <div class="info-section">
          <div class="section-title">订单信息</div>
          <div class="info-content">
            <div class="info-row">
              <span class="label">订单号：</span>
              <span class="value order-no">{{ order.order_no }}</span>
              <el-button 
                text 
                type="primary" 
                size="small"
                @click="copyOrderNo"
              >
                复制
              </el-button>
            </div>
            <div class="info-row">
              <span class="label">下单时间：</span>
              <span>{{ formatTime(order.created_at) }}</span>
            </div>
            <div v-if="order.payment_time" class="info-row">
              <span class="label">支付时间：</span>
              <span>{{ formatTime(order.payment_time) }}</span>
            </div>
            <div v-if="order.payment_method" class="info-row">
              <span class="label">支付方式：</span>
              <span>{{ getPaymentMethodText(order.payment_method) }}</span>
            </div>
            <div v-if="order.remark" class="info-row">
              <span class="label">订单备注：</span>
              <span>{{ order.remark }}</span>
            </div>
          </div>
        </div>
        
        <div class="price-section">
          <div class="price-row">
            <span class="label">商品总价</span>
            <span class="value">¥{{ order.product_amount.toFixed(2) }}</span>
          </div>
          <div class="price-row">
            <span class="label">配送费</span>
            <span class="value">
              {{ order.delivery_fee === 0 ? '免运费' : '¥' + order.delivery_fee.toFixed(2) }}
            </span>
          </div>
          <div class="price-row total">
            <span class="label">应付金额</span>
            <span class="value">¥{{ order.total_amount.toFixed(2) }}</span>
          </div>
        </div>
      </div>
      
      <div class="empty-state" v-else-if="!loading">
        <el-empty description="订单不存在">
          <router-link to="/orders">
            <el-button type="primary">查看订单列表</el-button>
          </router-link>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import { getOrder, cancelOrder, confirmReceipt } from '@/api/orders'

const router = useRouter()
const route = useRoute()

const loading = ref(false)
const order = ref<any>(null)

const statusMap: Record<string, { text: string; color: string }> = {
  pending_payment: { text: '待支付', color: '#e6a23c' },
  pending_delivery: { text: '待配送', color: '#409EFF' },
  pending_pickup: { text: '待自取', color: '#909399' },
  delivering: { text: '配送中', color: '#409EFF' },
  completed: { text: '已完成', color: '#67c23a' },
  cancelled: { text: '已取消', color: '#909399' }
}

const paymentMethodMap: Record<string, string> = {
  wechat: '微信支付',
  alipay: '支付宝'
}

const formatTime = (time: string) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

const getOrderStatusText = (status: string) => {
  return statusMap[status]?.text || status
}

const getStatusColor = (status: string) => {
  return statusMap[status]?.color || '#909399'
}

const getPaymentMethodText = (method: string) => {
  return paymentMethodMap[method] || method
}

const getTimeLeft = (createdAt: string) => {
  const now = dayjs()
  const created = dayjs(createdAt)
  const diff = now.diff(created, 'minute')
  const remaining = Math.max(0, 30 - diff)
  return `${remaining}分钟`
}

const copyOrderNo = () => {
  if (order.value) {
    navigator.clipboard.writeText(order.value.order_no).then(() => {
      ElMessage.success('订单号已复制')
    }).catch(() => {
      ElMessage.error('复制失败')
    })
  }
}

const goToProduct = (productId: number) => {
  router.push(`/products/${productId}`)
}

const fetchOrder = async () => {
  const orderId = route.params.id as string
  if (!orderId) return
  
  loading.value = true
  try {
    const res = await getOrder(parseInt(orderId))
    order.value = res
  } catch (error) {
    console.error('获取订单详情失败:', error)
    order.value = null
  } finally {
    loading.value = false
  }
}

const handleCancel = async () => {
  if (!order.value) return
  
  try {
    await ElMessageBox.confirm('确定要取消该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await cancelOrder(order.value.id)
    ElMessage.success('订单已取消')
    fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
    }
  }
}

const handleConfirm = async () => {
  if (!order.value) return
  
  try {
    await ElMessageBox.confirm('确定已收到商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await confirmReceipt(order.value.id)
    ElMessage.success('确认收货成功')
    fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认收货失败:', error)
    }
  }
}

onMounted(() => {
  fetchOrder()
})
</script>

<style lang="scss" scoped>
.order-detail-page {
  max-width: 900px;
  margin: 0 auto;
}

.order-detail-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.detail-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
  
  .page-title {
    flex: 1;
    font-size: 20px;
    color: #303133;
    margin: 0;
  }
}

.status-section {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 24px;
  
  .status-icon {
    flex-shrink: 0;
  }
  
  .status-info {
    flex: 1;
    
    h3 {
      margin: 0 0 8px 0;
      font-size: 20px;
      color: #303133;
    }
    
    p {
      margin: 0;
      font-size: 14px;
      color: #909399;
    }
  }
  
  .status-actions {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
}

.info-section {
  margin-bottom: 24px;
  
  .section-title {
    font-size: 16px;
    font-weight: bold;
    color: #303133;
    padding-bottom: 12px;
    border-bottom: 1px solid #e4e7ed;
    margin-bottom: 16px;
  }
  
  .info-content {
    .delivery-type {
      margin-bottom: 12px;
    }
    
    .info-row {
      display: flex;
      align-items: center;
      margin-bottom: 12px;
      
      &:last-child {
        margin-bottom: 0;
      }
      
      .label {
        width: 80px;
        color: #909399;
        font-size: 14px;
        flex-shrink: 0;
      }
      
      .value {
        color: #303133;
        font-size: 14px;
        
        &.order-no {
          font-family: monospace;
          color: #409EFF;
        }
      }
    }
  }
}

.items-content {
  .order-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 0;
    border-bottom: 1px solid #f0f0f0;
    cursor: pointer;
    
    &:last-child {
      border-bottom: none;
    }
    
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
    
    .item-info {
      flex: 1;
      
      .item-name {
        margin: 0 0 8px 0;
        font-size: 14px;
        color: #303133;
      }
      
      .item-price {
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
    
    .item-subtotal {
      font-size: 15px;
      font-weight: bold;
      color: #f56c6c;
    }
  }
}

.price-section {
  padding: 20px;
  background: #fafafa;
  border-radius: 8px;
  
  .price-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    &.total {
      padding-top: 12px;
      border-top: 1px solid #e4e7ed;
      
      .label {
        font-size: 16px;
        font-weight: bold;
        color: #303133;
      }
      
      .value {
        font-size: 22px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
    
    .label {
      font-size: 14px;
      color: #909399;
    }
    
    .value {
      font-size: 14px;
      color: #303133;
    }
  }
}

.empty-state {
  text-align: center;
  padding: 40px 0;
}

@media (max-width: 768px) {
  .order-detail-container {
    padding: 16px;
  }
  
  .status-section {
    flex-direction: column;
    text-align: center;
    
    .status-actions {
      width: 100%;
      flex-direction: row;
      justify-content: center;
    }
  }
  
  .items-content {
    .order-item {
      .item-subtotal {
        display: none;
      }
    }
  }
}
</style>
