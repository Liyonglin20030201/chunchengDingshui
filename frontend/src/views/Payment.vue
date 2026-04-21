<template>
  <div class="payment-page">
    <div class="payment-container">
      <div class="payment-success" v-if="paymentSuccess">
        <div class="success-icon">
          <el-icon :size="80" color="#67c23a"><CircleCheckFilled /></el-icon>
        </div>
        <h2 class="success-title">支付成功</h2>
        <p class="success-desc">您的订单已支付成功，请等待配送</p>
        <div class="order-info-box">
          <p><span>订单号：</span><span class="order-no">{{ order?.order_no }}</span></p>
          <p><span>支付金额：</span><span class="amount">¥{{ order?.total_amount?.toFixed(2) }}</span></p>
        </div>
        <div class="success-actions">
          <router-link to="/orders">
            <el-button type="primary" size="large">查看订单</el-button>
          </router-link>
          <router-link to="/products">
            <el-button size="large">继续购物</el-button>
          </router-link>
        </div>
      </div>
      
      <div class="payment-content" v-else>
        <div class="page-header">
          <router-link to="/orders" class="back-link">
            <el-icon><ArrowLeft /></el-icon>
            <span>返回订单</span>
          </router-link>
          <h2 class="page-title">订单支付</h2>
          <div class="placeholder-div"></div>
        </div>
        
        <div class="order-summary" v-if="order">
          <div class="summary-row">
            <span class="label">订单号</span>
            <span class="value order-no">{{ order.order_no }}</span>
          </div>
          <div class="summary-row">
            <span class="label">订单状态</span>
            <span class="value">
              <el-tag :type="getOrderStatusType(order.status)" size="small">
                {{ getOrderStatusText(order.status) }}
              </el-tag>
            </span>
          </div>
          <div class="summary-row total">
            <span class="label">应付金额</span>
            <span class="value price">¥{{ order.total_amount.toFixed(2) }}</span>
          </div>
        </div>
        
        <div class="payment-method-section">
          <h3 class="section-title">选择支付方式</h3>
          <div class="payment-options">
            <div 
              class="payment-option"
              :class="{ active: paymentMethod === 'wechat' }"
              @click="paymentMethod = 'wechat'"
            >
              <div class="option-icon wechat">
                <el-icon :size="36"><ChatDotRound /></el-icon>
              </div>
              <div class="option-info">
                <h4>微信支付</h4>
                <p>推荐使用，安全便捷</p>
              </div>
              <el-radio :model-value="paymentMethod" value="wechat" />
            </div>
            
            <div 
              class="payment-option"
              :class="{ active: paymentMethod === 'alipay' }"
              @click="paymentMethod = 'alipay'"
            >
              <div class="option-icon alipay">
                <el-icon :size="36"><Wallet /></el-icon>
              </div>
              <div class="option-info">
                <h4>支付宝</h4>
                <p>支付宝快捷支付</p>
              </div>
              <el-radio :model-value="paymentMethod" value="alipay" />
            </div>
          </div>
        </div>
        
        <div class="payment-qrcode-section" v-if="order && order.status === 'pending_payment'">
          <h3 class="section-title">扫码支付</h3>
          <div class="qrcode-container">
            <div class="qrcode-box">
              <canvas ref="qrcodeCanvas" class="qrcode-canvas"></canvas>
              <div class="qrcode-loading" v-if="qrcodeLoading">
                <el-icon class="loading-icon" :size="40"><Loading /></el-icon>
                <p>正在生成支付二维码...</p>
              </div>
              <div class="qrcode-expired" v-if="qrcodeExpired && !qrcodeLoading">
                <el-icon class="expired-icon" :size="40"><WarningFilled /></el-icon>
                <p>二维码已过期</p>
                <el-button type="primary" size="small" @click="refreshQrcode">刷新二维码</el-button>
              </div>
            </div>
            
            <div class="qrcode-info">
              <div class="info-row">
                <el-icon :size="18" color="#409EFF"><InfoFilled /></el-icon>
                <span>请使用{{ paymentMethodText }}扫描二维码</span>
              </div>
              <div class="countdown-row" v-if="!qrcodeExpired">
                <el-icon :size="16" color="#f56c6c"><Timer /></el-icon>
                <span>二维码有效时间：<span class="countdown">{{ countdownText }}</span></span>
              </div>
              <div class="amount-display">
                <span class="amount-label">支付金额</span>
                <span class="amount-value">¥{{ order.total_amount.toFixed(2) }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="polling-status" v-if="isPolling">
          <el-icon class="polling-icon" :size="20"><Loading /></el-icon>
          <span class="polling-text">正在等待支付结果...</span>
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
          <router-link to="/cart">
            <el-button size="large">返回购物车</el-button>
          </router-link>
        </div>
        
        <div class="payment-notice">
          <el-alert
            title="支付安全提示"
            type="info"
            :closable="false"
            show-icon
          >
            <template #default>
              <ul>
                <li>请在安全的网络环境下进行支付，避免使用公共WiFi</li>
                <li>支付二维码有效期为5分钟，请在有效期内完成支付</li>
                <li>如遇支付问题，请联系客服：400-888-8888</li>
                <li>支付完成后系统会自动跳转到订单页面</li>
              </ul>
            </template>
          </el-alert>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrderByNo, payOrder, getOrder } from '@/api/orders'

const route = useRoute()
const router = useRouter()

const qrcodeCanvas = ref<HTMLCanvasElement | null>(null)

const order = ref<any>(null)
const paymentMethod = ref('wechat')
const payLoading = ref(false)
const paymentSuccess = ref(false)

const qrcodeLoading = ref(false)
const qrcodeExpired = ref(false)
const isPolling = ref(false)

const QRCODE_EXPIRE_SECONDS = 300
const POLL_INTERVAL_MS = 2000
const MAX_POLL_COUNT = 150

let countdownTimer: ReturnType<typeof setInterval> | null = null
let pollTimer: ReturnType<typeof setTimeout> | null = null
let pollCount = 0
let remainingSeconds = QRCODE_EXPIRE_SECONDS

const statusMap: Record<string, { text: string; type: string }> = {
  pending_payment: { text: '待支付', type: 'warning' },
  pending_delivery: { text: '待配送', type: 'primary' },
  pending_pickup: { text: '待自取', type: 'info' },
  delivering: { text: '配送中', type: 'primary' },
  completed: { text: '已完成', type: 'success' },
  cancelled: { text: '已取消', type: 'info' }
}

const paymentMethodText = computed(() => {
  return paymentMethod.value === 'wechat' ? '微信' : '支付宝'
})

const countdownText = computed(() => {
  const minutes = Math.floor(remainingSeconds / 60)
  const seconds = remainingSeconds % 60
  return `${minutes}:${seconds.toString().padStart(2, '0')}`
})

const getOrderStatusText = (status: string) => {
  return statusMap[status]?.text || `未知状态(${status})`
}

const getOrderStatusType = (status: string) => {
  return statusMap[status]?.type || 'info'
}

const generateSimpleQRCode = (text: string) => {
  const canvas = qrcodeCanvas.value
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const size = 200
  canvas.width = size
  canvas.height = size
  
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(0, 0, size, size)
  
  ctx.fillStyle = '#000000'
  const cellSize = 8
  const gridSize = 21
  
  const centerX = (size - gridSize * cellSize) / 2
  const centerY = (size - gridSize * cellSize) / 2
  
  for (let i = 0; i < gridSize; i++) {
    for (let j = 0; j < gridSize; j++) {
      const hash = ((text.charCodeAt((i * gridSize + j) % text.length) + i * j) % 2) === 1
      if (hash) {
        ctx.fillRect(centerX + j * cellSize, centerY + i * cellSize, cellSize, cellSize)
      }
    }
  }
  
  const drawPositionMarker = (x: number, y: number) => {
    ctx.fillStyle = '#000000'
    ctx.fillRect(x, y, cellSize * 7, cellSize * 7)
    ctx.fillStyle = '#ffffff'
    ctx.fillRect(x + cellSize, y + cellSize, cellSize * 5, cellSize * 5)
    ctx.fillStyle = '#000000'
    ctx.fillRect(x + cellSize * 2, y + cellSize * 2, cellSize * 3, cellSize * 3)
  }
  
  drawPositionMarker(centerX, centerY)
  drawPositionMarker(centerX + (gridSize - 7) * cellSize, centerY)
  drawPositionMarker(centerX, centerY + (gridSize - 7) * cellSize)
  
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(centerX + cellSize * 6, centerY + cellSize * 9, cellSize * 9, cellSize * 3)
  
  ctx.font = '10px Arial'
  ctx.fillStyle = '#999999'
  ctx.textAlign = 'center'
  ctx.fillText(paymentMethodText.value + '支付', size / 2, size - 5)
}

const startCountdown = () => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
  
  remainingSeconds = QRCODE_EXPIRE_SECONDS
  qrcodeExpired.value = false
  
  countdownTimer = setInterval(() => {
    remainingSeconds--
    if (remainingSeconds <= 0) {
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
      qrcodeExpired.value = true
      stopPolling()
    }
  }, 1000)
}

const stopCountdown = () => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
}

const pollPaymentStatus = async () => {
  if (!order.value || paymentSuccess.value || qrcodeExpired.value) {
    return
  }
  
  pollCount++
  
  try {
    const res = await getOrder(order.value.id)
    if (res.status !== 'pending_payment') {
      stopPolling()
      stopCountdown()
      
      if (res.status === 'pending_delivery' || res.status === 'pending_pickup') {
        paymentSuccess.value = true
        order.value = res
        ElMessage.success('支付成功')
      } else if (res.status === 'cancelled') {
        ElMessage.warning('订单已取消')
        router.push('/orders')
      }
    } else if (pollCount < MAX_POLL_COUNT) {
      pollTimer = setTimeout(pollPaymentStatus, POLL_INTERVAL_MS)
    } else {
      stopPolling()
      ElMessage.info('支付超时，请重新发起支付')
    }
  } catch (error: any) {
    console.error('轮询支付状态失败:', error)
    
    if (pollCount < MAX_POLL_COUNT && !qrcodeExpired.value) {
      pollTimer = setTimeout(pollPaymentStatus, POLL_INTERVAL_MS)
    } else {
      stopPolling()
    }
  }
}

const startPolling = () => {
  stopPolling()
  pollCount = 0
  isPolling.value = true
  pollPaymentStatus()
}

const stopPolling = () => {
  if (pollTimer) {
    clearTimeout(pollTimer)
    pollTimer = null
  }
  isPolling.value = false
}

const generateQrcode = async () => {
  qrcodeLoading.value = true
  
  try {
    if (!order.value) return
    
    const qrcodeText = `payment:${order.value.order_no}:${paymentMethod.value}:${Date.now()}`
    
    await nextTick()
    generateSimpleQRCode(qrcodeText)
    
    startCountdown()
    startPolling()
    
  } catch (error: any) {
    console.error('生成二维码失败:', error)
    ElMessage.error(error.message || '生成支付二维码失败，请重试')
  } finally {
    qrcodeLoading.value = false
  }
}

const refreshQrcode = () => {
  generateQrcode()
}

const fetchOrder = async () => {
  const orderNo = route.params.orderNo as string
  if (!orderNo) return
  
  try {
    const res = await getOrderByNo(orderNo)
    order.value = res
    
    if (res.status === 'pending_payment') {
      await generateQrcode()
    } else if (res.status === 'pending_delivery' || res.status === 'pending_pickup' || res.status === 'completed') {
      paymentSuccess.value = true
    }
  } catch (error: any) {
    console.error('获取订单详情失败:', error)
    ElMessage.error(error.message || '获取订单信息失败')
    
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
  stopPolling()
  stopCountdown()
  
  try {
    await payOrder(order.value.id, paymentMethod.value)
    
    const updatedOrder = await getOrder(order.value.id)
    order.value = updatedOrder
    paymentSuccess.value = true
    ElMessage.success('支付成功')
  } catch (error: any) {
    console.error('支付失败:', error)
    ElMessage.error(error.message || '支付失败，请重试')
  } finally {
    payLoading.value = false
  }
}

watch(paymentMethod, () => {
  if (order.value && order.value.status === 'pending_payment' && !qrcodeLoading.value) {
    stopPolling()
    stopCountdown()
    generateQrcode()
  }
})

onMounted(() => {
  fetchOrder()
})

onUnmounted(() => {
  stopCountdown()
  stopPolling()
})
</script>

<style lang="scss" scoped>
.payment-page {
  max-width: 700px;
  margin: 0 auto;
  padding: 20px;
  min-height: 100vh;
}

.payment-container {
  background: #fff;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.payment-success {
  text-align: center;
  padding: 40px 20px;
  
  .success-icon {
    margin-bottom: 20px;
    animation: successPop 0.3s ease-out;
  }
  
  .success-title {
    font-size: 24px;
    color: #67c23a;
    margin: 0 0 8px 0;
  }
  
  .success-desc {
    color: #909399;
    margin: 0 0 24px 0;
    font-size: 14px;
  }
  
  .order-info-box {
    background: #f5f7fa;
    border-radius: 8px;
    padding: 16px 24px;
    margin-bottom: 24px;
    text-align: left;
    
    p {
      margin: 8px 0;
      display: flex;
      justify-content: space-between;
      
      span:first-child {
        color: #909399;
      }
      
      .order-no {
        font-family: monospace;
        color: #409EFF;
      }
      
      .amount {
        font-size: 18px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
  }
  
  .success-actions {
    display: flex;
    justify-content: center;
    gap: 16px;
  }
}

@keyframes successPop {
  0% { transform: scale(0.5); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
  
  .back-link {
    display: flex;
    align-items: center;
    gap: 4px;
    color: #909399;
    text-decoration: none;
    font-size: 14px;
    transition: color 0.2s;
    
    &:hover {
      color: #409EFF;
    }
  }
  
  .page-title {
    font-size: 20px;
    color: #303133;
    margin: 0;
  }
  
  .placeholder-div {
    width: 80px;
  }
}

.order-summary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 20px 24px;
  margin-bottom: 24px;
  color: #fff;
  
  .summary-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    
    &:not(:last-child) {
      border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .label {
      font-size: 14px;
      opacity: 0.9;
    }
    
    .value {
      font-size: 14px;
      
      &.order-no {
        font-family: monospace;
        background: rgba(255, 255, 255, 0.2);
        padding: 2px 8px;
        border-radius: 4px;
      }
      
      &.price {
        font-size: 28px;
        font-weight: bold;
      }
    }
    
    &.total {
      .label {
        font-size: 16px;
        font-weight: 500;
      }
    }
  }
}

.section-title {
  font-size: 16px;
  color: #303133;
  margin: 0 0 16px 0;
  font-weight: 500;
  
  &:before {
    content: '';
    display: inline-block;
    width: 4px;
    height: 16px;
    background: #409EFF;
    border-radius: 2px;
    margin-right: 8px;
    vertical-align: middle;
  }
}

.payment-method-section {
  margin-bottom: 24px;
  
  .payment-options {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }
  
  .payment-option {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 20px;
    border: 2px solid #e4e7ed;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    
    &:hover {
      border-color: #c0c4cc;
    }
    
    &.active {
      border-color: #409EFF;
      background: #ecf5ff;
    }
    
    .option-icon {
      width: 52px;
      height: 52px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      
      &.wechat {
        background: #07C160;
      }
      
      &.alipay {
        background: #1677FF;
      }
    }
    
    .option-info {
      flex: 1;
      
      h4 {
        margin: 0 0 4px 0;
        font-size: 15px;
        color: #303133;
        font-weight: 500;
      }
      
      p {
        margin: 0;
        font-size: 12px;
        color: #909399;
      }
    }
  }
}

.payment-qrcode-section {
  margin-bottom: 24px;
  
  .qrcode-container {
    display: flex;
    gap: 24px;
    padding: 20px;
    background: #fafafa;
    border-radius: 8px;
    
    @media (max-width: 600px) {
      flex-direction: column;
      align-items: center;
    }
  }
  
  .qrcode-box {
    position: relative;
    width: 220px;
    height: 220px;
    background: #fff;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #e4e7ed;
    flex-shrink: 0;
  }
  
  .qrcode-canvas {
    width: 200px;
    height: 200px;
  }
  
  .qrcode-loading,
  .qrcode-expired {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 8px;
    
    .loading-icon {
      animation: spin 1s linear infinite;
      color: #409EFF;
    }
    
    .expired-icon {
      color: #e6a23c;
    }
    
    p {
      margin: 12px 0;
      color: #606266;
      font-size: 14px;
    }
  }
  
  .qrcode-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 16px;
    
    @media (max-width: 600px) {
      text-align: center;
    }
    
    .info-row,
    .countdown-row {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #606266;
      font-size: 14px;
      
      @media (max-width: 600px) {
        justify-content: center;
      }
    }
    
    .countdown-row {
      .countdown {
        font-family: monospace;
        font-size: 18px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
    
    .amount-display {
      margin-top: 8px;
      padding: 16px;
      background: #fff;
      border-radius: 8px;
      border: 1px solid #e4e7ed;
      
      @media (max-width: 600px) {
        text-align: left;
      }
      
      .amount-label {
        font-size: 13px;
        color: #909399;
      }
      
      .amount-value {
        display: block;
        font-size: 28px;
        font-weight: bold;
        color: #f56c6c;
        margin-top: 4px;
      }
    }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.polling-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  margin-bottom: 16px;
  background: #ecf5ff;
  border-radius: 8px;
  
  .polling-icon {
    color: #409EFF;
    animation: spin 1s linear infinite;
  }
  
  .polling-text {
    color: #409EFF;
    font-size: 14px;
  }
}

.payment-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-bottom: 24px;
  
  @media (max-width: 600px) {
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
      margin: 6px 0;
      color: #606266;
      font-size: 13px;
      line-height: 1.6;
    }
  }
}

@media (max-width: 600px) {
  .payment-page {
    padding: 10px;
  }
  
  .payment-container {
    padding: 20px;
  }
  
  .payment-method-section {
    .payment-options {
      grid-template-columns: 1fr;
    }
  }
}
</style>
