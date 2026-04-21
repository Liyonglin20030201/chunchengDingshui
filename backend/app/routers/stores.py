from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Store
from app.schemas import StoreResponse

router = APIRouter()

@router.get("/", response_model=List[StoreResponse])
def get_stores(db: Session = Depends(get_db)):
    stores = db.query(Store).filter(
        Store.is_active == True
    ).order_by(Store.sort_order.asc()).all()
    return [StoreResponse.model_validate(s) for s in stores]

@router.get("/{store_id}", response_model=StoreResponse)
def get_store(store_id: int, db: Session = Depends(get_db)):
    store = db.query(Store).filter(
        Store.id == store_id,
        Store.is_active == True
    ).first()
    
    if not store:
        raise HTTPException(status_code=404, detail="门店不存在")
    
    return StoreResponse.model_validate(store)
