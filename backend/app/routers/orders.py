from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import random
import string
from app.database import get_db
from app.models import User, Order, OrderItem, CartItem, Product, Address, Store
from app.schemas import OrderCreate, OrderResponse, OrderListResponse
from app.routers.auth import get_current_user

router = APIRouter()

DELIVERY_FEE = 5.0
FREE_DELIVERY_THRESHOLD = 50.0

def generate_order_no():
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=6))
    return f"CC{timestamp}{random_str}"

@router.post("/", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.selected == True
    ).all()
    
    if not cart_items:
        raise HTTPException(status_code=400, detail="购物车为空")
    
    product_amount = 0.0
    order_items = []
    
    for cart_item in cart_items:
        product = db.query(Product).filter(Product.id == cart_item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"商品 {cart_item.product_id} 不存在")
        if product.stock < cart_item.quantity:
            raise HTTPException(status_code=400, detail=f"商品 {product.name} 库存不足")
        
        item_total = product.price * cart_item.quantity
        product_amount += item_total
        
        order_item = OrderItem(
            product_id=product.id,
            product_name=product.name,
            product_image=product.image,
            price=product.price,
            quantity=cart_item.quantity,
            total_price=item_total
        )
        order_items.append(order_item)
    
    delivery_fee = 0.0
    if order_data.delivery_type == "delivery":
        if not order_data.address_id:
            raise HTTPException(status_code=400, detail="请选择收货地址")
        
        address = db.query(Address).filter(
            Address.id == order_data.address_id,
            Address.user_id == current_user.id
        ).first()
        if not address:
            raise HTTPException(status_code=404, detail="收货地址不存在")
        
        if product_amount < FREE_DELIVERY_THRESHOLD:
            delivery_fee = DELIVERY_FEE
    else:
        if not order_data.store_id:
            raise HTTPException(status_code=400, detail="请选择门店")
        
        store = db.query(Store).filter(
            Store.id == order_data.store_id,
            Store.is_active == True
        ).first()
        if not store:
            raise HTTPException(status_code=404, detail="门店不存在")
    
    total_amount = product_amount + delivery_fee
    
    order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        address_id=order_data.address_id,
        store_id=order_data.store_id,
        delivery_type=order_data.delivery_type,
        total_amount=total_amount,
        product_amount=product_amount,
        delivery_fee=delivery_fee,
        status="pending_payment",
        payment_method=order_data.payment_method,
        remark=order_data.remark
    )
    
    db.add(order)
    db.flush()
    
    for order_item in order_items:
        order_item.order_id = order.id
        db.add(order_item)
        
        product = db.query(Product).filter(Product.id == order_item.product_id).first()
        product.stock -= order_item.quantity
    
    db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.selected == True
    ).delete()
    
    db.commit()
    db.refresh(order)
    
    return OrderResponse.model_validate(order)

@router.get("/", response_model=OrderListResponse)
def get_orders(
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return OrderListResponse(
        total=total,
        orders=[OrderResponse.model_validate(o) for o in orders]
    )

@router.get("/{order_id}", response_model=OrderResponse)
def get_order_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return OrderResponse.model_validate(order)

@router.post("/{order_id}/pay")
def pay_order(
    order_id: int,
    payment_method: str = "wechat",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.status != "pending_payment":
        raise HTTPException(status_code=400, detail="订单状态不正确")
    
    order.status = "pending_delivery" if order.delivery_type == "delivery" else "pending_pickup"
    order.payment_method = payment_method
    order.payment_time = datetime.now()
    
    db.commit()
    
    return {"message": "支付成功", "order_no": order.order_no}

@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.status not in ["pending_payment"]:
        raise HTTPException(status_code=400, detail="订单无法取消")
    
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.stock += item.quantity
    
    order.status = "cancelled"
    db.commit()
    
    return {"message": "订单已取消"}

@router.post("/{order_id}/confirm")
def confirm_receipt(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.status not in ["pending_delivery", "pending_pickup", "delivering"]:
        raise HTTPException(status_code=400, detail="订单状态不正确")
    
    order.status = "completed"
    db.commit()
    
    return {"message": "确认收货成功"}
