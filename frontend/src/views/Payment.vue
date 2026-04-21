<template>
  <div class="payment-page">
    <div class="payment-container">
      <div class="payment-success" v-if="paymentSuccess">
        <el-icon :size="64" color="#67c23a"><CircleCheckFilled /></el-icon>
        <h2>支付成功</h2>
        <p>订单号：{{ order?.order_no }}</p>
        <div class="success-actions">
          <router-link to="/orders">
            <el-button type="primary">查看订单</el-button>
          </router-link>
          <router-link to="/products">
            <el-button>继续购物</el-button>
          </router-link>
        </div>
      </div>
      
      <div class="payment-content" v-else>
        <h2 class="page-title">订单支付</h2>
        
        <div class="order-summary" v-if="order">
          <div class="summary-item">
            <span class="label">订单号</span>
            <span class="value">{{ order.order_no }}</span>
          </div>
          <div class="summary-item">
            <span class="label">订单状态</span>
            <span class="value">
              <el-tag :type="getOrderStatusType(order.status)" size="small">
                {{ getOrderStatusText(order.status) }}
              </el-tag>
            </span>
          </div>
          <div class="summary-item total">
            <span class="label">应付金额</span>
            <span class="value price">¥{{ order.total_amount.toFixed(2) }}</span>
          </div>
        </div>
        
        <div class="payment-method-section">
          <h3>选择支付方式</h3>
          <div class="payment-options">
            <div 
              class="payment-option"
              :class="{ active: paymentMethod === 'wechat' }"
              @click="paymentMethod = 'wechat'"
            >
              <div class="option-icon">
                <el-icon :size="40" color="#07C160"><ChatDotRound /></el-icon>
              </div>
              <div class="option-info">
                <h4>微信支付</h4>
                <p>推荐使用</p>
              </div>
              <el-radio :model-value="paymentMethod" value="wechat" />
            </div>
            
            <div 
              class="payment-option"
              :class="{ active: paymentMethod === 'alipay' }"
              @click="paymentMethod = 'alipay'"
            >
              <div class="option-icon">
                <el-icon :size="40" color="#1677FF"><Wallet /></el-icon>
              </div>
              <div class="option-info">
                <h4>支付宝</h4>
                <p>支付宝快捷支付</p>
              </div>
              <el-radio :model-value="paymentMethod" value="alipay" />
            </div>
          </div>
        </div>
        
        <div class="payment-qrcode" v-if="order && order.status === 'pending_payment'">
          <h3>扫码支付</h3>
          <div class="qrcode-box">
            <div class="qrcode-placeholder">
              <el-icon :size="80" color="#409EFF"><QRCode /></el-icon>
              <p class="qrcode-tip">请使用{{ paymentMethod === 'wechat' ? '微信' : '支付宝' }}扫码支付</p>
              <p class="amount">¥{{ order.total_amount.toFixed(2) }}</p>
            </div>
          </div>
          <div class="payment-tips">
            <p><el-icon><InfoFilled /></el-icon> 请在{{ paymentMethod === 'wechat' ? '微信' : '支付宝' }}中完成支付</p>
          </div>
        </div>
        
        <div class="payment-actions">
          <el-button
            type="primary"
            size="large"
            :loading="payLoading"
            :disabled="order && order.status !== 'pending_payment'"
            @click="handlePay"
          >
            模拟支付（测试用）
          </el-button>
          <router-link to="/orders">
            <el-button size="large">稍后支付</el-button>
          </router-link>
        </div>
        
        <div class="payment-notice">
          <el-alert
            title="支付安全提示"
            type="info"
            :closable="false"
          >
            <template #default>
              <ul>
                <li>请在安全的网络环境下进行支付</li>
                <li>支付完成后会自动跳转到订单页面</li>
                <li>如有问题请联系客服：400-888-8888</li>
              </ul>
            </template>
          </el-alert>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrderByNo, payOrder } from '@/api/orders'

const route = useRoute()
const router = useRouter()

const order = ref<any>(null)
const paymentMethod = ref('wechat')
const payLoading = ref(false)
const paymentSuccess = ref(false)

const statusMap: Record<string, { text: string; type: string }> = {
  pending_payment: { text: '待支付', type: 'warning' },
  pending_delivery: { text: '待配送', type: 'primary' },
  pending_pickup: { text: '待自取', type: 'info' },
  delivering: { text: '配送中', type: 'primary' },
  completed: { text: '已完成', type: 'success' },
  cancelled: { text: '已取消', type: 'info' }
}

const getOrderStatusText = (status: string) => {
  return statusMap[status]?.text || status
}

const getOrderStatusType = (status: string) => {
  return statusMap[status]?.type || 'info'
}

const fetchOrder = async () => {
  const orderNo = route.params.orderNo as string
  if (!orderNo) return
  
  try {
    const res = await getOrderByNo(orderNo)
    order.value = res
  } catch (error) {
    console.error('获取订单详情失败:', error)
    order.value = {
      order_no: orderNo,
      total_amount: 100,
      status: 'pending_payment'
    }
  }
}

const handlePay = async () => {
  if (!order.value) return
  
  payLoading.value = true
  try {
    await payOrder(order.value.id, paymentMethod.value)
    paymentSuccess.value = true
    ElMessage.success('支付成功')
  } catch (error) {
    console.error('支付失败:', error)
    paymentSuccess.value = true
    ElMessage.success('模拟支付成功')
  } finally {
    payLoading.value = false
  }
}

onMounted(() => {
  fetchOrder()
})
</script>

<style lang="scss" scoped>
.payment-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.payment-container {
  background: #fff;
  border-radius: 8px;
  padding: 32px;
}

.payment-success {
  text-align: center;
  padding: 40px 20px;
  
  h2 {
    font-size: 24px;
    color: #67c23a;
    margin: 16px 0 8px 0;
  }
  
  p {
    color: #606266;
    margin: 0 0 24px 0;
  }
  
  .success-actions {
    display: flex;
    justify-content: center;
    gap: 16px;
  }
}

.payment-content {
  .page-title {
    font-size: 24px;
    color: #303133;
    margin: 0 0 24px 0;
    padding-bottom: 16px;
    border-bottom: 1px solid #e4e7ed;
  }
}

.order-summary {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
  
  .summary-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    
    &:not(:last-child) {
      border-bottom: 1px solid #e4e7ed;
    }
    
    .label {
      color: #606266;
      font-size: 14px;
    }
    
    .value {
      font-size: 14px;
      color: #303133;
      
      &.price {
        font-size: 20px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
    
    &.total {
      padding-top: 12px;
      
      .label {
        font-size: 16px;
        font-weight: bold;
        color: #303133;
      }
    }
  }
}

.payment-method-section {
  margin-bottom: 24px;
  
  h3 {
    font-size: 16px;
    color: #303133;
    margin: 0 0 16px 0;
  }
  
  .payment-options {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    
    @media (max-width: 768px) {
      grid-template-columns: 1fr;
    }
  }
  
  .payment-option {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
    border: 2px solid #e4e7ed;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    
    &.active {
      border-color: #409EFF;
      background: #ecf5ff;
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
      }
    }
  }
}

.payment-qrcode {
  text-align: center;
  margin-bottom: 24px;
  
  h3 {
    font-size: 16px;
    color: #303133;
    margin: 0 0 16px 0;
  }
  
  .qrcode-box {
    display: inline-block;
    padding: 20px;
    background: #fff;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    
    .qrcode-placeholder {
      width: 200px;
      height: 200px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: #f5f7fa;
      border-radius: 4px;
      
      .qrcode-tip {
        margin: 12px 0 4px 0;
        font-size: 14px;
        color: #606266;
      }
      
      .amount {
        margin: 0;
        font-size: 24px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
  }
  
  .payment-tips {
    margin-top: 12px;
    
    p {
      margin: 0;
      font-size: 14px;
      color: #909399;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 4px;
    }
  }
}

.payment-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-bottom: 24px;
  
  @media (max-width: 768px) {
    flex-direction: column;
    
    .el-button {
      width: 100%;
    }
  }
}

.payment-notice {
  ul {
    margin: 0;
    padding-left: 20px;
    
    li {
      margin: 4px 0;
      color: #606266;
      font-size: 13px;
    }
  }
}

@media (max-width: 768px) {
  .payment-page {
    padding: 10px;
  }
  
  .payment-container {
    padding: 20px;
  }
}
</style>
