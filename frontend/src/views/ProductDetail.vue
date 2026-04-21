<template>
  <div class="product-detail-page" v-loading="loading">
    <el-breadcrumb separator="/" class="breadcrumb">
      <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item :to="{ path: '/products' }">商品</el-breadcrumb-item>
      <el-breadcrumb-item>{{ product?.name }}</el-breadcrumb-item>
    </el-breadcrumb>
    
    <div class="product-content" v-if="product">
      <div class="product-gallery">
        <el-image
          :src="product.image || 'https://picsum.photos/400/400?random=' + product.id'"
          :preview-src-list="[product.image || 'https://picsum.photos/400/400?random=' + product.id']"
          fit="contain"
          class="main-image"
        />
      </div>
      
      <div class="product-info">
        <h1 class="product-name">{{ product.name }}</h1>
        
        <div class="product-tags">
          <el-tag v-if="product.is_hot" type="danger">热门</el-tag>
          <el-tag v-if="product.is_new" type="success">新品</el-tag>
          <el-tag v-if="product.stock === 0" type="info">缺货</el-tag>
        </div>
        
        <div class="product-price-section">
          <div class="price-row">
            <span class="price-label">售价</span>
            <span class="price-current">¥{{ product.price }}</span>
            <span v-if="product.original_price > product.price" class="price-original">¥{{ product.original_price }}</span>
          </div>
        </div>
        
        <div class="product-meta">
          <div class="meta-item">
            <span class="meta-label">品牌：</span>
            <span class="meta-value">{{ product.brand || '-' }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">容量：</span>
            <span class="meta-value">{{ product.capacity || '-' }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">库存：</span>
            <span class="meta-value" :class="{ 'out-of-stock': product.stock === 0 }">
              {{ product.stock }}件
            </span>
          </div>
        </div>
        
        <div class="product-description" v-if="product.description">
          <h4>商品介绍</h4>
          <p>{{ product.description }}</p>
        </div>
        
        <div class="quantity-section">
          <span class="quantity-label">购买数量：</span>
          <el-input-number
            v-model="quantity"
            :min="1"
            :max="product.stock || 999"
            :disabled="product.stock === 0"
          />
        </div>
        
        <div class="action-section">
          <el-button
            type="primary"
            size="large"
            :loading="addLoading"
            :disabled="product.stock === 0"
            @click="handleAddToCart"
          >
            加入购物车
          </el-button>
          <el-button
            size="large"
            :disabled="product.stock === 0"
            @click="handleBuyNow"
          >
            立即购买
          </el-button>
        </div>
        
        <div class="delivery-info">
          <el-alert
            title="配送说明"
            type="info"
            :closable="false"
            show-icon
          >
            <template #default>
              <ul>
                <li>配送范围：昆明市主城区（五华、盘龙、官渡、西山）</li>
                <li>运费规则：满50元免运费，不满50元运费5元</li>
                <li>配送时间：8:00 - 20:00</li>
                <li>到店自取：免运费，可到就近门店自取</li>
              </ul>
            </template>
          </el-alert>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getProduct } from '@/api/products'
import { addToCart } from '@/api/cart'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const cartStore = useCartStore()

const loading = ref(false)
const addLoading = ref(false)
const product = ref<any>(null)
const quantity = ref(1)

const fetchProduct = async () => {
  const productId = route.params.id as string
  if (!productId) return
  
  loading.value = true
  try {
    const res = await getProduct(Number(productId))
    product.value = res
  } catch (error) {
    console.error('获取商品详情失败:', error)
    product.value = {
      id: Number(productId),
      name: '云南山泉天然矿泉水',
      price: 12,
      original_price: 15,
      brand: '云南山泉',
      capacity: '18.9L',
      stock: 100,
      image: '',
      description: '源自云南深层地下水，富含多种矿物质，口感甘甜，是家庭日常饮用水的理想选择。',
      is_hot: true,
      is_new: false
    }
  } finally {
    loading.value = false
  }
}

const handleAddToCart = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  
  if (!product.value) return
  
  addLoading.value = true
  try {
    await addToCart(product.value.id, quantity.value)
    await cartStore.fetchCart()
    ElMessage.success('已加入购物车')
  } catch (error) {
    console.error('加入购物车失败:', error)
  } finally {
    addLoading.value = false
  }
}

const handleBuyNow = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  
  if (!product.value) return
  
  addLoading.value = true
  try {
    await addToCart(product.value.id, quantity.value)
    await cartStore.fetchCart()
    router.push('/cart')
  } catch (error) {
    console.error('加入购物车失败:', error)
  } finally {
    addLoading.value = false
  }
}

onMounted(() => {
  fetchProduct()
})
</script>

<style lang="scss" scoped>
.product-detail-page {
  max-width: 1200px;
  margin: 0 auto;
}

.breadcrumb {
  margin-bottom: 20px;
}

.product-content {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  display: flex;
  gap: 40px;
  
  @media (max-width: 768px) {
    flex-direction: column;
    gap: 20px;
  }
}

.product-gallery {
  width: 400px;
  flex-shrink: 0;
  
  @media (max-width: 768px) {
    width: 100%;
  }
  
  .main-image {
    width: 100%;
    height: 400px;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
  }
}

.product-info {
  flex: 1;
  
  .product-name {
    font-size: 24px;
    color: #303133;
    margin: 0 0 12px 0;
  }
  
  .product-tags {
    margin-bottom: 16px;
    
    .el-tag {
      margin-right: 8px;
    }
  }
  
  .product-price-section {
    background: #f5f7fa;
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 16px;
    
    .price-row {
      display: flex;
      align-items: baseline;
      gap: 12px;
      
      .price-label {
        color: #606266;
        font-size: 14px;
      }
      
      .price-current {
        font-size: 28px;
        font-weight: bold;
        color: #f56c6c;
      }
      
      .price-original {
        font-size: 16px;
        color: #c0c4cc;
        text-decoration: line-through;
      }
    }
  }
  
  .product-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 24px;
    margin-bottom: 20px;
    
    .meta-item {
      display: flex;
      align-items: center;
      
      .meta-label {
        color: #909399;
        font-size: 14px;
      }
      
      .meta-value {
        color: #606266;
        font-size: 14px;
        
        &.out-of-stock {
          color: #f56c6c;
        }
      }
    }
  }
  
  .product-description {
    margin-bottom: 20px;
    padding: 16px;
    background: #fafafa;
    border-radius: 8px;
    
    h4 {
      margin: 0 0 8px 0;
      color: #303133;
      font-size: 15px;
    }
    
    p {
      margin: 0;
      color: #606266;
      line-height: 1.6;
    }
  }
  
  .quantity-section {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 24px;
    
    .quantity-label {
      color: #606266;
      font-size: 14px;
    }
  }
  
  .action-section {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
    
    .el-button {
      padding: 12px 40px;
    }
  }
  
  .delivery-info {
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
}
</style>
