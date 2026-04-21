<template>
  <div class="app-container">
    <el-container>
      <el-header v-if="showHeader" class="app-header">
        <div class="header-content">
          <router-link to="/" class="logo">
            <el-icon :size="32" color="#409EFF"><Watermelon /></el-icon>
            <span class="logo-text">春城订水</span>
          </router-link>
          
          <div class="header-search" v-if="!isLoginPage">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索桶装水、瓶装水..."
              style="width: 400px"
              @keyup.enter="handleSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </div>
          
          <div class="header-nav">
            <router-link to="/" class="nav-item">首页</router-link>
            <router-link to="/products" class="nav-item">商品</router-link>
            <router-link to="/cart" class="nav-item cart-link">
              <el-icon><ShoppingCart /></el-icon>
              <el-badge :value="cartCount" :hidden="cartCount === 0" class="cart-badge">
                购物车
              </el-badge>
            </router-link>
            
            <div v-if="userStore.isLoggedIn" class="user-menu">
              <el-dropdown @command="handleCommand">
                <span class="user-info">
                  <el-avatar :size="32" icon="UserFilled" />
                  <span class="username">{{ userStore.userInfo?.username || '用户' }}</span>
                  <el-icon><ArrowDown /></el-icon>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                    <el-dropdown-item command="orders">我的订单</el-dropdown-item>
                    <el-dropdown-item command="addresses">地址管理</el-dropdown-item>
                    <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
            <router-link v-else to="/login" class="nav-item login-btn">
              <el-button type="primary">登录</el-button>
            </router-link>
          </div>
        </div>
      </el-header>
      
      <el-main class="app-main">
        <router-view />
      </el-main>
      
      <el-footer v-if="showFooter" class="app-footer">
        <div class="footer-content">
          <div class="footer-section">
            <h4>关于我们</h4>
            <p>春城订水 - 昆明本地专业订水平台</p>
            <p>服务热线：400-888-8888</p>
          </div>
          <div class="footer-section">
            <h4>服务时间</h4>
            <p>周一至周日 8:00 - 20:00</p>
            <p>全年无休，竭诚为您服务</p>
          </div>
          <div class="footer-section">
            <h4>配送范围</h4>
            <p>昆明市主城区（五华、盘龙、官渡、西山）</p>
            <p>满50元免运费，不满50元运费5元</p>
          </div>
        </div>
        <div class="footer-bottom">
          <p>© 2024 春城订水 版权所有</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { computed, watch, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const searchKeyword = ref('')

const showHeader = computed(() => {
  return !['/login', '/register'].includes(route.path)
})

const showFooter = computed(() => {
  return !['/login', '/register'].includes(route.path)
})

const isLoginPage = computed(() => {
  return ['/login', '/register'].includes(route.path)
})

const cartCount = computed(() => {
  return cartStore.totalCount
})

watch(() => route.path, () => {
  if (userStore.isLoggedIn) {
    cartStore.fetchCart()
  }
}, { immediate: true })

const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    router.push(`/products?keyword=${encodeURIComponent(searchKeyword.value)}`)
  }
}

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'orders':
      router.push('/orders')
      break
    case 'addresses':
      router.push('/addresses')
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
        router.push('/')
        ElMessage.success('已退出登录')
      }).catch(() => {})
      break
  }
}
</script>

<style lang="scss" scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.el-container {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.app-header {
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
  padding: 0;
  
  .header-content {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 60px;
    padding: 0 20px;
  }
  
  .logo {
    display: flex;
    align-items: center;
    text-decoration: none;
    color: #333;
    
    .logo-text {
      margin-left: 8px;
      font-size: 20px;
      font-weight: bold;
      color: #409EFF;
    }
  }
  
  .header-nav {
    display: flex;
    align-items: center;
    gap: 24px;
    
    .nav-item {
      text-decoration: none;
      color: #606266;
      font-size: 16px;
      transition: color 0.3s;
      
      &:hover, &.router-link-active {
        color: #409EFF;
      }
      
      &.cart-link {
        display: flex;
        align-items: center;
        gap: 4px;
        
        .cart-badge {
          :deep(.el-badge__content) {
            top: -8px;
            right: -12px;
          }
        }
      }
      
      &.login-btn {
        .el-button {
          padding: 8px 20px;
        }
      }
    }
    
    .user-menu {
      .user-info {
        display: flex;
        align-items: center;
        gap: 8px;
        cursor: pointer;
        color: #606266;
        
        &:hover {
          color: #409EFF;
        }
        
        .username {
          max-width: 80px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
  }
}

.app-main {
  flex: 1;
  background-color: #f5f7fa;
  padding: 20px;
}

.app-footer {
  background-color: #303133;
  color: #fff;
  padding: 0;
  
  .footer-content {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    justify-content: space-around;
    padding: 30px 20px;
    
    .footer-section {
      h4 {
        margin-bottom: 16px;
        font-size: 16px;
        color: #fff;
      }
      
      p {
        margin: 8px 0;
        color: #c0c4cc;
        font-size: 14px;
      }
    }
  }
  
  .footer-bottom {
    border-top: 1px solid #4a4a4a;
    text-align: center;
    padding: 16px;
    color: #909399;
    font-size: 14px;
  }
}

@media (max-width: 768px) {
  .app-header {
    .header-content {
      padding: 0 10px;
      flex-wrap: wrap;
      height: auto;
      padding: 10px;
    }
    
    .header-search {
      order: 3;
      width: 100%;
      margin-top: 10px;
      
      .el-input {
        width: 100% !important;
      }
    }
    
    .header-nav {
      gap: 12px;
      
      .nav-item {
        font-size: 14px;
      }
    }
  }
  
  .app-footer {
    .footer-content {
      flex-direction: column;
      gap: 20px;
      text-align: center;
    }
  }
}
</style>
