from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, CartItem, Product
from app.schemas import CartItemCreate, CartItemUpdate, CartSummary, CartItemResponse
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=CartSummary)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).order_by(CartItem.created_at.desc()).all()
    
    items_response = []
    total_count = 0
    total_amount = 0.0
    selected_count = 0
    selected_amount = 0.0
    
    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            item_response = CartItemResponse(
                id=item.id,
                product_id=item.product_id,
                product_name=product.name,
                product_image=product.image,
                price=product.price,
                quantity=item.quantity,
                selected=item.selected,
                created_at=item.created_at
            )
            items_response.append(item_response)
            
            total_count += item.quantity
            total_amount += product.price * item.quantity
            
            if item.selected:
                selected_count += item.quantity
                selected_amount += product.price * item.quantity
    
    return CartSummary(
        items=items_response,
        total_count=total_count,
        total_amount=total_amount,
        selected_count=selected_count,
        selected_amount=selected_amount
    )

@router.post("/", response_model=CartItemResponse)
def add_to_cart(
    item_data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == item_data.product_id,
        Product.is_active == True
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    if product.stock < item_data.quantity:
        raise HTTPException(status_code=400, detail="库存不足")
    
    existing_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == item_data.product_id
    ).first()
    
    if existing_item:
        existing_item.quantity += item_data.quantity
        if existing_item.quantity > product.stock:
            existing_item.quantity = product.stock
        db.commit()
        db.refresh(existing_item)
    else:
        new_item = CartItem(
            user_id=current_user.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            selected=True
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        existing_item = new_item
    
    return CartItemResponse(
        id=existing_item.id,
        product_id=existing_item.product_id,
        product_name=product.name,
        product_image=product.image,
        price=product.price,
        quantity=existing_item.quantity,
        selected=existing_item.selected,
        created_at=existing_item.created_at
    )

@router.put("/{item_id}", response_model=CartItemResponse)
def update_cart_item(
    item_id: int,
    item_data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="购物车项不存在")
    
    product = db.query(Product).filter(Product.id == cart_item.product_id).first()
    
    if item_data.quantity is not None:
        if product and product.stock < item_data.quantity:
            raise HTTPException(status_code=400, detail="库存不足")
        cart_item.quantity = item_data.quantity
    
    if item_data.selected is not None:
        cart_item.selected = item_data.selected
    
    db.commit()
    db.refresh(cart_item)
    
    return CartItemResponse(
        id=cart_item.id,
        product_id=cart_item.product_id,
        product_name=product.name if product else "",
        product_image=product.image if product else None,
        price=product.price if product else 0,
        quantity=cart_item.quantity,
        selected=cart_item.selected,
        created_at=cart_item.created_at
    )

@router.delete("/{item_id}")
def remove_from_cart(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="购物车项不存在")
    
    db.delete(cart_item)
    db.commit()
    
    return {"message": "已从购物车移除"}

@router.delete("/")
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).delete()
    db.commit()
    
    return {"message": "购物车已清空"}
