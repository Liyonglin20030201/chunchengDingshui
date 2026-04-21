from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
from app.database import get_db
from app.models import Product, Category, Banner, Store, Announcement
from app.schemas import (
    ProductResponse, ProductListResponse, CategoryResponse,
    BannerResponse, StoreResponse, AnnouncementResponse, HomeDataResponse
)

router = APIRouter()

@router.get("/home", response_model=HomeDataResponse)
def get_home_data(db: Session = Depends(get_db)):
    banners = db.query(Banner).filter(
        Banner.is_active == True
    ).order_by(Banner.sort_order.asc()).all()
    
    hot_products = db.query(Product).filter(
        Product.is_active == True,
        Product.is_hot == True
    ).order_by(Product.sort_order.asc()).limit(10).all()
    
    new_products = db.query(Product).filter(
        Product.is_active == True,
        Product.is_new == True
    ).order_by(Product.created_at.desc()).limit(10).all()
    
    stores = db.query(Store).filter(
        Store.is_active == True
    ).order_by(Store.sort_order.asc()).all()
    
    announcements = db.query(Announcement).filter(
        Announcement.is_active == True
    ).order_by(Announcement.sort_order.asc()).limit(5).all()
    
    return HomeDataResponse(
        banners=[BannerResponse.model_validate(b) for b in banners],
        hot_products=[ProductResponse.model_validate(p) for p in hot_products],
        new_products=[ProductResponse.model_validate(p) for p in new_products],
        stores=[StoreResponse.model_validate(s) for s in stores],
        announcements=[AnnouncementResponse.model_validate(a) for a in announcements]
    )

@router.get("/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).filter(
        Category.is_active == True
    ).order_by(Category.sort_order.asc()).all()
    return [CategoryResponse.model_validate(c) for c in categories]

@router.get("/", response_model=ProductListResponse)
def get_products(
    category_id: Optional[int] = Query(None, description="分类ID"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    is_hot: Optional[bool] = Query(None, description="是否热门"),
    is_new: Optional[bool] = Query(None, description="是否新品"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    query = db.query(Product).filter(Product.is_active == True)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if keyword:
        query = query.filter(
            or_(
                Product.name.contains(keyword),
                Product.description.contains(keyword),
                Product.brand.contains(keyword)
            )
        )
    if is_hot is not None:
        query = query.filter(Product.is_hot == is_hot)
    if is_new is not None:
        query = query.filter(Product.is_new == is_new)
    
    total = query.count()
    
    products = query.order_by(Product.sort_order.asc(), Product.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return ProductListResponse(
        total=total,
        products=[ProductResponse.model_validate(p) for p in products]
    )

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_active == True
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    return ProductResponse.model_validate(product)
