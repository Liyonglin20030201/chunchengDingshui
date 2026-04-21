<template>
  <div class="products-page">
    <div class="filter-section">
      <div class="filter-item">
        <span class="filter-label">分类：</span>
        <el-radio-group v-model="filterForm.category_id" @change="handleFilter">
          <el-radio-button :value="null">全部</el-radio-button>
          <el-radio-button 
            v-for="cat in categories" 
            :key="cat.id" 
            :value="cat.id"
          >
            {{ cat.name }}
          </el-radio-button>
        </el-radio-group>
      </div>
      
      <div class="filter-item" v-if="filterForm.keyword">
        <el-tag :closable="true" @close="clearKeyword">
          搜索：{{ filterForm.keyword }}
        </el-tag>
      </div>
    </div>
    
    <div class="product-content">
      <div class="product-grid" v-loading="loading">
        <div 
          v-for="product in products" 
          :key="product.id" 
          class="product-card"
          @click="goToProduct(product.id)"
        >
          <div class="product-image">
            <img :src="product.image || 'https://picsum.photos/300/300?random=' + product.id" :alt="product.name" />
            <el-tag v-if="product.is_hot" type="danger" class="tag-hot">热门</el-tag>
            <el-tag v-else-if="product.is_new" type="success" class="tag-new">新品</el-tag>
            <el-tag v-if="product.stock === 0" type="info" class="tag-out">缺货</el-tag>
          </div>
          <div class="product-info">
            <h4 class="product-name">{{ product.name }}</h4>
            <p class="product-desc">{{ product.brand }} · {{ product.capacity }} · 库存{{ product.stock }}件</p>
            <div class="product-price">
              <span class="price-current">¥{{ product.price }}</span>
              <span v-if="product.original_price > product.price" class="price-original">¥{{ product.original_price }}</span>
            </div>
            <div class="product-actions">
              <el-button 
                type="primary" 
                size="small" 
                :disabled="product.stock === 0"
                @click.stop="addToCart(product)"
              >
                加入购物车
              </el-button>
            </div>
          </div>
        </div>
      </div>
      
      <div class="empty-state" v-if="!loading && products.length === 0">
        <el-empty description="暂无商品" />
      </div>
      
      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="filterForm.page"
          v-model:page-size="filterForm.page_size"
          :page-sizes="[12, 24, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="handleFilter"
          @current-change="handleFilter"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getProducts, getCategories } from '@/api/products'
import { addToCart as addToCartApi } from '@/api/cart'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const cartStore = useCartStore()

const loading = ref(false)
const products = ref([])
const categories = ref([])
const total = ref(0)

const filterForm = reactive({
  category_id: null as number | null,
  keyword: '',
  is_hot: null as boolean | null,
  is_new: null as boolean | null,
  page: 1,
  page_size: 12
})

const fetchCategories = async () => {
  try {
    const res = await getCategories()
    categories.value = res
  } catch (error) {
    console.error('获取分类失败:', error)
    categories.value = [
      { id: 1, name: '桶装水' },
      { id: 2, name: '瓶装水' },
      { id: 3, name: '饮水机' },
      { id: 4, name: '配件' }
    ]
  }
}

const fetchProducts = async () => {
  loading.value = true
  try {
    const params: any = {
      page: filterForm.page,
      page_size: filterForm.page_size
    }
    if (filterForm.category_id) params.category_id = filterForm.category_id
    if (filterForm.keyword) params.keyword = filterForm.keyword
    if (filterForm.is_hot !== null) params.is_hot = filterForm.is_hot
    if (filterForm.is_new !== null) params.is_new = filterForm.is_new
    
    const res = await getProducts(params)
    products.value = res.products || []
    total.value = res.total || 0
  } catch (error) {
    console.error('获取商品列表失败:', error)
    products.value = [
      { id: 1, name: '云南山泉天然矿泉水', price: 12, original_price: 15, brand: '云南山泉', capacity: '18.9L', stock: 100, image: '', is_hot: true, is_new: false },
      { id: 2, name: '石林天外天天然矿泉水', price: 15, original_price: 18, brand: '石林天外天', capacity: '18.9L', stock: 80, image: '', is_hot: true, is_new: false },
      { id: 3, name: '珍茗金龙天然泉水', price: 14, original_price: 16, brand: '珍茗金龙', capacity: '18.9L', stock: 0, image: '', is_hot: false, is_new: true },
      { id: 4, name: '农夫山泉天然水', price: 16, original_price: 18, brand: '农夫山泉', capacity: '18.9L', stock: 50, image: '', is_hot: false, is_new: true }
    ]
    total.value = 4
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  filterForm.page = 1
  fetchProducts()
}

const goToProduct = (id: number) => {
  router.push(`/products/${id}`)
}

const addToCart = async (product: any) => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  
  try {
    await addToCartApi(product.id, 1)
    await cartStore.fetchCart()
    ElMessage.success('已加入购物车')
  } catch (error) {
    console.error('加入购物车失败:', error)
  }
}

const clearKeyword = () => {
  filterForm.keyword = ''
  handleFilter()
}

onMounted(() => {
  fetchCategories()
  
  if (route.query.keyword) {
    filterForm.keyword = route.query.keyword as string
  }
  if (route.query.is_hot) {
    filterForm.is_hot = route.query.is_hot === 'true'
  }
  if (route.query.is_new) {
    filterForm.is_new = route.query.is_new === 'true'
  }
  
  fetchProducts()
})

watch(() => route.query, () => {
  if (route.query.keyword) {
    filterForm.keyword = route.query.keyword as string
  }
  if (route.query.is_hot) {
    filterForm.is_hot = route.query.is_hot === 'true'
  }
  if (route.query.is_new) {
    filterForm.is_new = route.query.is_new === 'true'
  }
  fetchProducts()
})
</script>

<style lang="scss" scoped>
.products-page {
  max-width: 1200px;
  margin: 0 auto;
}

.filter-section {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  
  .filter-item {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .filter-label {
      color: #606266;
      font-weight: 500;
    }
  }
}

.product-content {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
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
    
    .tag-out {
      position: absolute;
      top: 10px;
      right: 10px;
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
      margin-bottom: 12px;
      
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
    
    .product-actions {
      display: flex;
      justify-content: flex-end;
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
  .product-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }
  
  .filter-section {
    padding: 12px;
  }
  
  .product-content {
    padding: 12px;
  }
}
</style>
