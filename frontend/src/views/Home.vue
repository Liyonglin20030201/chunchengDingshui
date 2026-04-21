<template>
  <div class="home-page">
    <div class="banner-section">
      <el-carousel :interval="4000" arrow="always" height="300px">
        <el-carousel-item v-for="banner in banners" :key="banner.id">
          <div class="banner-item" :style="{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }">
            <div class="banner-content">
              <h2>{{ banner.title || '春城订水' }}</h2>
              <p>昆明本地专业订水平台</p>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>
    
    <div class="main-content">
      <div class="section-title">
        <h3><el-icon><Fire /></el-icon> 热门桶装水</h3>
        <router-link to="/products?is_hot=true" class="more-link">查看更多 <el-icon><ArrowRight /></el-icon></router-link>
      </div>
      
      <div class="product-grid">
        <div 
          v-for="product in hotProducts" 
          :key="product.id" 
          class="product-card"
          @click="goToProduct(product.id)"
        >
          <div class="product-image">
            <img :src="product.image || 'https://picsum.photos/300/300?random=' + product.id" :alt="product.name" />
            <el-tag v-if="product.is_hot" type="danger" class="tag-hot">热门</el-tag>
            <el-tag v-else-if="product.is_new" type="success" class="tag-new">新品</el-tag>
          </div>
          <div class="product-info">
            <h4 class="product-name">{{ product.name }}</h4>
            <p class="product-desc">{{ product.brand }} · {{ product.capacity }}</p>
            <div class="product-price">
              <span class="price-current">¥{{ product.price }}</span>
              <span v-if="product.original_price > product.price" class="price-original">¥{{ product.original_price }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="section-title" v-if="newProducts.length > 0">
        <h3><el-icon><Star /></el-icon> 新品推荐</h3>
        <router-link to="/products?is_new=true" class="more-link">查看更多 <el-icon><ArrowRight /></el-icon></router-link>
      </div>
      
      <div class="product-grid" v-if="newProducts.length > 0">
        <div 
          v-for="product in newProducts" 
          :key="product.id" 
          class="product-card"
          @click="goToProduct(product.id)"
        >
          <div class="product-image">
            <img :src="product.image || 'https://picsum.photos/300/300?random=' + product.id" :alt="product.name" />
            <el-tag type="success" class="tag-new">新品</el-tag>
          </div>
          <div class="product-info">
            <h4 class="product-name">{{ product.name }}</h4>
            <p class="product-desc">{{ product.brand }} · {{ product.capacity }}</p>
            <div class="product-price">
              <span class="price-current">¥{{ product.price }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="section-title">
        <h3><el-icon><OfficeBuilding /></el-icon> 自取门店</h3>
      </div>
      
      <div class="store-grid">
        <div v-for="store in stores" :key="store.id" class="store-card">
          <div class="store-icon">
            <el-icon :size="40" color="#409EFF"><Location /></el-icon>
          </div>
          <div class="store-info">
            <h4>{{ store.name }}</h4>
            <p><el-icon><Location /></el-icon> {{ store.address }}</p>
            <p v-if="store.phone"><el-icon><Phone /></el-icon> {{ store.phone }}</p>
            <p v-if="store.business_hours"><el-icon><Clock /></el-icon> {{ store.business_hours }}</p>
          </div>
        </div>
      </div>
      
      <div class="notice-section">
        <div class="section-title">
          <h3><el-icon><InfoFilled /></el-icon> 订水须知</h3>
        </div>
        <div class="notice-content">
          <el-alert
            title="配送说明"
            type="info"
            :closable="false"
            show-icon
          >
            <template #default>
              <ul class="notice-list">
                <li>配送范围：昆明市主城区（五华、盘龙、官渡、西山）</li>
                <li>配送时间：8:00 - 20:00</li>
                <li>运费规则：满50元免运费，不满50元运费5元</li>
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
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getHomeData } from '@/api/products'

const router = useRouter()

const banners = ref([
  { id: 1, title: '新用户首单立减10元', image: '' },
  { id: 2, title: '满50元免运费', image: '' },
  { id: 3, title: '品牌桶装水特惠', image: '' }
])

const hotProducts = ref([])
const newProducts = ref([])
const stores = ref([])

const fetchHomeData = async () => {
  try {
    const res = await getHomeData()
    if (res.banners && res.banners.length > 0) {
      banners.value = res.banners
    }
    hotProducts.value = res.hot_products || []
    newProducts.value = res.new_products || []
    stores.value = res.stores || []
  } catch (error) {
    console.error('获取首页数据失败:', error)
    hotProducts.value = [
      { id: 1, name: '云南山泉天然矿泉水', price: 12, original_price: 15, brand: '云南山泉', capacity: '18.9L', image: '', is_hot: true },
      { id: 2, name: '石林天外天天然矿泉水', price: 15, original_price: 18, brand: '石林天外天', capacity: '18.9L', image: '', is_hot: true },
      { id: 3, name: '珍茗金龙天然泉水', price: 14, original_price: 16, brand: '珍茗金龙', capacity: '18.9L', image: '', is_hot: true },
      { id: 4, name: '农夫山泉天然水', price: 16, original_price: 18, brand: '农夫山泉', capacity: '18.9L', image: '', is_hot: true }
    ]
    stores.value = [
      { id: 1, name: '春城订水-五华店', address: '昆明市五华区人民中路168号', phone: '0871-68888881', business_hours: '8:00-20:00' },
      { id: 2, name: '春城订水-盘龙店', address: '昆明市盘龙区北京路898号', phone: '0871-68888882', business_hours: '8:00-20:00' }
    ]
  }
}

const goToProduct = (id) => {
  router.push(`/products/${id}`)
}

onMounted(() => {
  fetchHomeData()
})
</script>

<style lang="scss" scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
}

.banner-section {
  margin-bottom: 30px;
  border-radius: 8px;
  overflow: hidden;
  
  .banner-item {
    height: 300px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .banner-content {
      text-align: center;
      color: #fff;
      
      h2 {
        font-size: 36px;
        margin-bottom: 12px;
      }
      
      p {
        font-size: 18px;
        opacity: 0.9;
      }
    }
  }
}

.main-content {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  
  h3 {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 20px;
    color: #303133;
    margin: 0;
  }
  
  .more-link {
    display: flex;
    align-items: center;
    gap: 4px;
    color: #909399;
    text-decoration: none;
    font-size: 14px;
    
    &:hover {
      color: #409EFF;
    }
  }
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.product-card {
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
  
  .product-image {
    position: relative;
    height: 200px;
    background: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    
    img {
      max-width: 100%;
      max-height: 100%;
      object-fit: cover;
    }
    
    .el-tag {
      position: absolute;
      top: 10px;
      left: 10px;
    }
  }
  
  .product-info {
    padding: 16px;
    
    .product-name {
      font-size: 16px;
      color: #303133;
      margin: 0 0 8px 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    
    .product-desc {
      font-size: 13px;
      color: #909399;
      margin: 0 0 12px 0;
    }
    
    .product-price {
      display: flex;
      align-items: baseline;
      gap: 8px;
      
      .price-current {
        font-size: 20px;
        font-weight: bold;
        color: #f56c6c;
      }
      
      .price-original {
        font-size: 14px;
        color: #c0c4cc;
        text-decoration: line-through;
      }
    }
  }
}

.store-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.store-card {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  gap: 16px;
  align-items: flex-start;
  
  .store-icon {
    background: #ecf5ff;
    padding: 12px;
    border-radius: 8px;
  }
  
  .store-info {
    flex: 1;
    
    h4 {
      margin: 0 0 8px 0;
      font-size: 16px;
      color: #303133;
    }
    
    p {
      margin: 4px 0;
      font-size: 14px;
      color: #606266;
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }
}

.notice-section {
  margin-top: 30px;
  
  .notice-list {
    margin: 0;
    padding-left: 20px;
    
    li {
      margin: 8px 0;
      color: #606266;
    }
  }
}

@media (max-width: 768px) {
  .product-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }
  
  .store-grid {
    grid-template-columns: 1fr;
  }
  
  .main-content {
    padding: 16px;
  }
  
  .banner-section {
    margin-bottom: 16px;
  }
}
</style>
