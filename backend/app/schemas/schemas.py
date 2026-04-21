from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    phone: str = Field(..., min_length=11, max_length=11, description="手机号")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=20, description="密码")
    username: Optional[str] = Field(None, max_length=50, description="用户名")

class UserLogin(UserBase):
    password: str = Field(..., min_length=6, max_length=20, description="密码")

class UserResponse(UserBase):
    id: int
    username: Optional[str] = None
    avatar: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class CategoryBase(BaseModel):
    name: str = Field(..., max_length=50, description="分类名称")
    description: Optional[str] = Field(None, description="分类描述")

class CategoryResponse(CategoryBase):
    id: int
    sort_order: int
    is_active: bool
    
    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    name: str = Field(..., max_length=100, description="商品名称")
    description: Optional[str] = Field(None, description="商品描述")
    price: float = Field(..., gt=0, description="商品价格")
    original_price: Optional[float] = Field(None, gt=0, description="原价")
    capacity: Optional[str] = Field(None, max_length=50, description="容量")
    brand: Optional[str] = Field(None, max_length=50, description="品牌")
    stock: int = Field(default=0, ge=0, description="库存")
    image: Optional[str] = Field(None, description="商品图片")
    category_id: Optional[int] = Field(None, description="分类ID")

class ProductResponse(ProductBase):
    id: int
    is_hot: bool
    is_new: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None
    
    class Config:
        from_attributes = True

class ProductListResponse(BaseModel):
    total: int
    products: List[ProductResponse]
    
    class Config:
        from_attributes = True

class CartItemCreate(BaseModel):
    product_id: int = Field(..., description="商品ID")
    quantity: int = Field(default=1, ge=1, description="数量")

class CartItemUpdate(BaseModel):
    quantity: Optional[int] = Field(None, ge=1, description="数量")
    selected: Optional[bool] = Field(None, description="是否选中")

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_image: Optional[str]
    price: float
    quantity: int
    selected: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class CartSummary(BaseModel):
    items: List[CartItemResponse]
    total_count: int
    total_amount: float
    selected_count: int
    selected_amount: float
    
    class Config:
        from_attributes = True

class AddressBase(BaseModel):
    name: str = Field(..., max_length=50, description="收货人姓名")
    phone: str = Field(..., min_length=11, max_length=11, description="收货人电话")
    province: Optional[str] = Field(None, max_length=50, description="省份")
    city: Optional[str] = Field(None, max_length=50, description="城市")
    district: Optional[str] = Field(None, max_length=50, description="区县")
    detail: str = Field(..., max_length=255, description="详细地址")
    is_default: bool = Field(default=False, description="是否默认地址")

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, min_length=11, max_length=11)
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    detail: Optional[str] = None
    is_default: Optional[bool] = None

class AddressResponse(AddressBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class StoreBase(BaseModel):
    name: str = Field(..., max_length=100, description="门店名称")
    address: str = Field(..., max_length=255, description="门店地址")
    phone: Optional[str] = Field(None, max_length=20, description="联系电话")
    business_hours: Optional[str] = Field(None, max_length=255, description="营业时间")
    latitude: Optional[float] = Field(None, description="纬度")
    longitude: Optional[float] = Field(None, description="经度")

class StoreResponse(StoreBase):
    id: int
    is_active: bool
    sort_order: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_image: Optional[str]
    price: float
    quantity: int
    total_price: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    delivery_type: str = Field(default="delivery", description="配送方式: delivery-送货上门, pickup-到店自取")
    address_id: Optional[int] = Field(None, description="地址ID(送货上门时必填)")
    store_id: Optional[int] = Field(None, description="门店ID(到店自取时必填)")
    remark: Optional[str] = Field(None, max_length=500, description="备注")
    payment_method: Optional[str] = Field(None, description="支付方式: wechat, alipay")

class OrderCreate(OrderBase):
    pass

class OrderResponse(OrderBase):
    id: int
    order_no: str
    user_id: int
    total_amount: float
    product_amount: float
    delivery_fee: float
    status: str
    payment_time: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    address: Optional[AddressResponse] = None
    store: Optional[StoreResponse] = None
    
    class Config:
        from_attributes = True

class OrderListResponse(BaseModel):
    total: int
    orders: List[OrderResponse]
    
    class Config:
        from_attributes = True

class BannerResponse(BaseModel):
    id: int
    title: Optional[str]
    image: str
    link: Optional[str]
    sort_order: int
    
    class Config:
        from_attributes = True

class AnnouncementBase(BaseModel):
    title: str = Field(..., max_length=100, description="公告标题")
    content: str = Field(..., description="公告内容")
    type: str = Field(default="notice", description="公告类型")

class AnnouncementResponse(AnnouncementBase):
    id: int
    sort_order: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class HomeDataResponse(BaseModel):
    banners: List[BannerResponse]
    hot_products: List[ProductResponse]
    new_products: List[ProductResponse]
    stores: List[StoreResponse]
    announcements: List[AnnouncementResponse]
    
    class Config:
        from_attributes = True
