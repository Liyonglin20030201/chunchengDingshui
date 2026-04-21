<template>
  <div class="orders-page">
    <div class="orders-container">
      <h2 class="page-title">我的订单</h2>
      
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="待支付" name="pending_payment" />
        <el-tab-pane label="待配送" name="pending_delivery" />
        <el-tab-pane label="待自取" name="pending_pickup" />
        <el-tab-pane label="已完成" name="completed" />
        <el-tab-pane label="已取消" name="cancelled" />
      </el-tabs>
      
      <div class="orders-list" v-loading="loading">
        <div v-for="order in orders" :key="order.id" class="order-card">
          <div class="order-header">
            <div class="order-info">
              <span class="order-no">订单号：{{ order.order_no }}</span>
              <span class="order-time">{{ formatTime(order.created_at) }}</span>
              <el-tag :type="getOrderStatusType(order.status)" size="small">
                {{ getOrderStatusText(order.status) }}
              </el-tag>
            </div>
          </div>
          
          <div class="order-items">
            <div 
              v-for="item in order.items" 
              :key="item.id" 
              class="order-item"
              @click="goToProduct(item.product_id)"
            >
              <div class="item-image">
                <img :src="item.product_image || 'https://picsum.photos/80/80?random=' + item.id'" :alt="item.product_name" />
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
          
          <div class="order-footer">
            <div class="order-delivery">
              <el-tag :type="order.delivery_type === 'delivery' ? 'primary' : 'success'" size="small">
                {{ order.delivery_type === 'delivery' ? '送货上门' : '到店自取' }}
              </el-tag>
              <span v-if="order.address" class="delivery-info">
                {{ order.address.name }} {{ order.address.phone }} - {{ order.address.detail }}
              </span>
              <span v-else-if="order.store" class="delivery-info">
                {{ order.store.name }} - {{ order.store.address }}
              </span>
            </div>
            
            <div class="order-actions">
              <div class="order-total">
                <span class="total-label">共{{ order.items.reduce((sum: number, item: any) => sum + item.quantity, 0) }}件商品</span>
                <span class="total-price">
                  订单金额：<span class="price">¥{{ order.total_amount.toFixed(2) }}</span>
                </span>
              </div>
              
              <div class="action-buttons">
                <router-link :to="'/orders/' + order.id">
                  <el-button size="small">查看详情</el-button>
                </router-link>
                
                <el-button
                  v-if="order.status === 'pending_payment'"
                  type="primary"
                  size="small"
                  @click="handlePay(order)"
                >
                  去支付
                </el-button>
                
                <el-button
                  v-if="order.status === 'pending_payment'"
                  type="danger"
                  size="small"
                  text
                  @click="handleCancel(order)"
                >
                  取消订单
                </el-button>
                
                <el-button
                  v-if="['pending_delivery', 'pending_pickup', 'delivering'].includes(order.status)"
                  type="success"
                  size="small"
                  @click="handleConfirm(order)"
                >
                  确认收货
                </el-button>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="!loading && orders.length === 0" class="empty-state">
          <el-empty description="暂无订单">
            <router-link to="/products">
              <el-button type="primary">去逛逛</el-button>
            </router-link>
          </el-empty>
        </div>
      </div>
      
      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchOrders"
          @current-change="fetchOrders"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import { getOrders, cancelOrder, confirmReceipt } from '@/api/orders'

const router = useRouter()
const route = useRoute()

const loading = ref(false)
const activeTab = ref('all')
const orders = ref([])
const total = ref(0)

const pagination = reactive({
  page: 1,
  page_size: 10
})

const statusMap: Record<string, { text: string; type: string }> = {
  pending_payment: { text: '待支付', type: 'warning' },
  pending_delivery: { text: '待配送', type: 'primary' },
  pending_pickup: { text: '待自取', type: 'info' },
  delivering: { text: '配送中', type: 'primary' },
  completed: { text: '已完成', type: 'success' },
  cancelled: { text: '已取消', type: 'info' }
}

const formatTime = (time: string) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm')
}

const getOrderStatusText = (status: string) => {
  return statusMap[status]?.text || status
}

const getOrderStatusType = (status: string) => {
  return statusMap[status]?.type || 'info'
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const params: any = {
      page: pagination.page,
      page_size: pagination.page_size
    }
    if (activeTab.value !== 'all') {
      params.status = activeTab.value
    }
    
    const res = await getOrders(params)
    orders.value = res.orders || []
    total.value = res.total || 0
  } catch (error) {
    console.error('获取订单列表失败:', error)
    orders.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleTabChange = () => {
  pagination.page = 1
  fetchOrders()
}

const goToProduct = (productId: number) => {
  router.push(`/products/${productId}`)
}

const handlePay = (order: any) => {
  router.push(`/payment/${order.order_no}`)
}

const handleCancel = async (order: any) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await cancelOrder(order.id)
    ElMessage.success('订单已取消')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
    }
  }
}

const handleConfirm = async (order: any) => {
  try {
    await ElMessageBox.confirm('确定已收到商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await confirmReceipt(order.id)
    ElMessage.success('确认收货成功')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认收货失败:', error)
    }
  }
}

onMounted(() => {
  if (route.query.status) {
    activeTab.value = route.query.status as string
  }
  fetchOrders()
})
</script>

<style lang="scss" scoped>
.orders-page {
  max-width: 1200px;
  margin: 0 auto;
}

.orders-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.page-title {
  font-size: 24px;
  color: #303133;
  margin: 0 0 20px 0;
}

.orders-list {
  margin-top: 20px;
}

.order-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 16px;
  overflow: hidden;
}

.order-header {
  background: #f5f7fa;
  padding: 12px 20px;
  
  .order-info {
    display: flex;
    align-items: center;
    gap: 16px;
    
    .order-no {
      font-size: 14px;
      color: #303133;
    }
    
    .order-time {
      font-size: 13px;
      color: #909399;
    }
  }
}

.order-items {
  padding: 16px 20px;
}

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

.order-footer {
  padding: 16px 20px;
  background: #fafafa;
  
  .order-delivery {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    
    .delivery-info {
      font-size: 13px;
      color: #606266;
    }
  }
  
  .order-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .order-total {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .total-label {
        font-size: 13px;
        color: #909399;
      }
      
      .total-price {
        font-size: 14px;
        color: #303133;
        
        .price {
          font-size: 18px;
          font-weight: bold;
          color: #f56c6c;
        }
      }
    }
    
    .action-buttons {
      display: flex;
      gap: 8px;
    }
  }
}

.empty-state {
  padding: 40px 0;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

@media (max-width: 768px) {
  .orders-container {
    padding: 16px;
  }
  
  .order-header {
    .order-info {
      flex-wrap: wrap;
      gap: 8px;
    }
  }
  
  .order-item {
    .item-subtotal {
      display: none;
    }
  }
  
  .order-footer {
    .order-actions {
      flex-direction: column;
      gap: 12px;
      align-items: stretch;
      
      .order-total {
        justify-content: space-between;
      }
      
      .action-buttons {
        justify-content: flex-end;
      }
    }
  }
}
</style>
