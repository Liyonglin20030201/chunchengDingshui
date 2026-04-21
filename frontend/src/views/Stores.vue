<template>
  <div class="stores-page">
    <div class="stores-container">
      <h2 class="page-title">门店信息</h2>
      
      <div class="search-section">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索门店名称或地址"
          style="max-width: 400px"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
      </div>
      
      <div class="stores-list" v-loading="loading">
        <div v-for="store in filteredStores" :key="store.id" class="store-card">
          <div class="store-image">
            <img :src="store.image || 'https://picsum.photos/300/200?random=' + store.id" :alt="store.name" />
          </div>
          <div class="store-content">
            <div class="store-header">
              <h3 class="store-name">{{ store.name }}</h3>
              <el-tag v-if="store.is_active" type="success" size="small">营业中</el-tag>
              <el-tag v-else type="info" size="small">休息中</el-tag>
            </div>
            
            <div class="store-info">
              <div class="info-item">
                <el-icon><Location /></el-icon>
                <span>{{ store.address }}</span>
              </div>
              <div class="info-item" v-if="store.phone">
                <el-icon><Phone /></el-icon>
                <span>{{ store.phone }}</span>
              </div>
              <div class="info-item" v-if="store.business_hours">
                <el-icon><Clock /></el-icon>
                <span>营业时间：{{ store.business_hours }}</span>
              </div>
            </div>
            
            <div class="store-footer">
              <div class="store-tags" v-if="store.features">
                <el-tag 
                  v-for="(tag, index) in store.features.split(',')" 
                  :key="index"
                  size="small"
                  style="margin-right: 4px"
                >
                  {{ tag.trim() }}
                </el-tag>
              </div>
              <el-button type="primary" @click="handleSelectStore(store)">选择此门店</el-button>
            </div>
          </div>
        </div>
        
        <div v-if="!loading && filteredStores.length === 0" class="empty-state">
          <el-empty description="暂无门店信息" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getStores } from '@/api/stores'

const router = useRouter()

const loading = ref(false)
const stores = ref([])
const searchKeyword = ref('')

const filteredStores = computed(() => {
  if (!searchKeyword.value) return stores.value
  
  const keyword = searchKeyword.value.toLowerCase()
  return stores.value.filter((store: any) => 
    store.name.toLowerCase().includes(keyword) ||
    store.address.toLowerCase().includes(keyword)
  )
})

const fetchStores = async () => {
  loading.value = true
  try {
    const res = await getStores()
    stores.value = res
  } catch (error) {
    console.error('获取门店列表失败:', error)
    stores.value = [
      {
        id: 1,
        name: '春城订水旗舰店',
        address: '昆明市五华区人民中路123号',
        phone: '0871-12345678',
        business_hours: '08:00 - 20:00',
        image: '',
        is_active: true,
        features: '支持刷卡,支持支付宝,支持微信支付'
      },
      {
        id: 2,
        name: '春城订水分店（盘龙区）',
        address: '昆明市盘龙区北京路456号',
        phone: '0871-87654321',
        business_hours: '08:00 - 20:00',
        image: '',
        is_active: true,
        features: '免费停车,免费WiFi,支持刷卡'
      },
      {
        id: 3,
        name: '春城订水分店（官渡区）',
        address: '昆明市官渡区关上街道789号',
        phone: '0871-11112222',
        business_hours: '08:00 - 20:00',
        image: '',
        is_active: true,
        features: '支持刷卡,支持微信支付'
      }
    ]
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  console.log('搜索门店:', searchKeyword.value)
}

const handleSelectStore = (store: any) => {
  ElMessage.success(`已选择：${store.name}`)
  router.push('/')
}

onMounted(() => {
  fetchStores()
})
</script>

<style lang="scss" scoped>
.stores-page {
  max-width: 1200px;
  margin: 0 auto;
}

.stores-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.page-title {
  font-size: 24px;
  color: #303133;
  margin: 0 0 20px 0;
}

.search-section {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.stores-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 20px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.store-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }
  
  .store-image {
    height: 180px;
    overflow: hidden;
    
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }
  
  .store-content {
    padding: 16px;
  }
  
  .store-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    
    .store-name {
      margin: 0;
      font-size: 18px;
      font-weight: bold;
      color: #303133;
    }
  }
  
  .store-info {
    margin-bottom: 16px;
    
    .info-item {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
      font-size: 14px;
      color: #606266;
      
      &:last-child {
        margin-bottom: 0;
      }
    }
  }
  
  .store-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 12px;
    border-top: 1px solid #f0f0f0;
    
    .store-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
  }
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px 0;
}
</style>
