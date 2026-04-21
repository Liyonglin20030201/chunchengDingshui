<template>
  <div class="addresses-page">
    <div class="addresses-container">
      <div class="page-header">
        <h2 class="page-title">地址管理</h2>
        <el-button type="primary" @click="handleAddAddress">
          <el-icon><Plus /></el-icon>
          新增地址
        </el-button>
      </div>
      
      <div class="address-list" v-loading="loading">
        <div 
          v-for="addr in addresses" 
          :key="addr.id" 
          class="address-card"
          :class="{ 'default-card': addr.is_default }"
        >
          <div class="address-content">
            <div class="address-header">
              <span class="name">{{ addr.name }}</span>
              <span class="phone">{{ addr.phone }}</span>
              <el-tag v-if="addr.is_default" type="primary" size="small">默认</el-tag>
            </div>
            <div class="address-detail">
              {{ addr.province || '云南省' }} {{ addr.city || '昆明市' }} {{ addr.district || '' }} {{ addr.detail }}
            </div>
          </div>
          <div class="address-actions">
            <el-button 
              v-if="!addr.is_default" 
              type="primary" 
              text 
              size="small"
              @click="handleSetDefault(addr)"
            >
              设为默认
            </el-button>
            <el-button type="primary" text size="small" @click="handleEditAddress(addr)">
              编辑
            </el-button>
            <el-button type="danger" text size="small" @click="handleDelete(addr)">
              删除
            </el-button>
          </div>
        </div>
        
        <div v-if="!loading && addresses.length === 0" class="empty-state">
          <el-empty description="暂无收货地址">
            <el-button type="primary" @click="handleAddAddress">新增地址</el-button>
          </el-empty>
        </div>
      </div>
    </div>
    
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑地址' : '新增地址'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="addressFormRef"
        :model="addressForm"
        :rules="addressRules"
        label-width="80px"
      >
        <el-form-item label="收货人" prop="name">
          <el-input v-model="addressForm.name" placeholder="请输入收货人姓名" />
        </el-form-item>
        
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="addressForm.phone" placeholder="请输入手机号" />
        </el-form-item>
        
        <el-form-item label="省份" prop="province">
          <el-input v-model="addressForm.province" placeholder="请输入省份" />
        </el-form-item>
        
        <el-form-item label="城市" prop="city">
          <el-input v-model="addressForm.city" placeholder="请输入城市" />
        </el-form-item>
        
        <el-form-item label="区县" prop="district">
          <el-input v-model="addressForm.district" placeholder="请输入区县" />
        </el-form-item>
        
        <el-form-item label="详细地址" prop="detail">
          <el-input
            v-model="addressForm.detail"
            type="textarea"
            placeholder="请输入详细地址，如街道、门牌号等"
            :rows="2"
          />
        </el-form-item>
        
        <el-form-item label="设为默认">
          <el-switch v-model="addressForm.is_default" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { getAddresses, addAddress, updateAddress, deleteAddress, setDefaultAddress } from '@/api/user'

const loading = ref(false)
const addresses = ref([])

const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const addressFormRef = ref<FormInstance>()

const addressForm = reactive({
  id: null as number | null,
  name: '',
  phone: '',
  province: '云南省',
  city: '昆明市',
  district: '',
  detail: '',
  is_default: false
})

const addressRules: FormRules = {
  name: [{ required: true, message: '请输入收货人姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  detail: [{ required: true, message: '请输入详细地址', trigger: 'blur' }]
}

const fetchAddresses = async () => {
  loading.value = true
  try {
    const res = await getAddresses()
    addresses.value = res
  } catch (error) {
    console.error('获取地址列表失败:', error)
    addresses.value = []
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  addressForm.id = null
  addressForm.name = ''
  addressForm.phone = ''
  addressForm.province = '云南省'
  addressForm.city = '昆明市'
  addressForm.district = ''
  addressForm.detail = ''
  addressForm.is_default = false
}

const handleAddAddress = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleEditAddress = (addr: any) => {
  isEdit.value = true
  addressForm.id = addr.id
  addressForm.name = addr.name
  addressForm.phone = addr.phone
  addressForm.province = addr.province || '云南省'
  addressForm.city = addr.city || '昆明市'
  addressForm.district = addr.district || ''
  addressForm.detail = addr.detail
  addressForm.is_default = addr.is_default
  dialogVisible.value = true
}

const handleSetDefault = async (addr: any) => {
  try {
    await setDefaultAddress(addr.id)
    ElMessage.success('已设为默认地址')
    fetchAddresses()
  } catch (error) {
    console.error('设置默认地址失败:', error)
  }
}

const handleDelete = async (addr: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该地址吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deleteAddress(addr.id)
    ElMessage.success('已删除')
    fetchAddresses()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除地址失败:', error)
    }
  }
}

const handleSubmit = async () => {
  if (!addressFormRef.value) return
  
  await addressFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const addressData = {
          name: addressForm.name,
          phone: addressForm.phone,
          province: addressForm.province,
          city: addressForm.city,
          district: addressForm.district,
          detail: addressForm.detail,
          is_default: addressForm.is_default
        }
        
        if (isEdit.value && addressForm.id) {
          await updateAddress(addressForm.id, addressData)
          ElMessage.success('修改成功')
        } else {
          await addAddress(addressData)
          ElMessage.success('添加成功')
        }
        
        dialogVisible.value = false
        fetchAddresses()
      } catch (error) {
        console.error('提交地址失败:', error)
        ElMessage.error('操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchAddresses()
})
</script>

<style lang="scss" scoped>
.addresses-page {
  max-width: 1000px;
  margin: 0 auto;
}

.addresses-container {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
  
  .page-title {
    font-size: 20px;
    color: #303133;
    margin: 0;
  }
}

.address-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.address-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }
  
  &.default-card {
    border-color: #409EFF;
    background: #ecf5ff;
  }
}

.address-content {
  margin-bottom: 12px;
  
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
  
  .address-detail {
    font-size: 13px;
    color: #909399;
    line-height: 1.5;
  }
}

.address-actions {
  display: flex;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px 0;
}
</style>
