from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Address
from app.schemas import AddressCreate, AddressUpdate, AddressResponse
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[AddressResponse])
def get_addresses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    addresses = db.query(Address).filter(
        Address.user_id == current_user.id
    ).order_by(Address.is_default.desc(), Address.created_at.desc()).all()
    return [AddressResponse.model_validate(a) for a in addresses]

@router.get("/default", response_model=AddressResponse)
def get_default_address(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.user_id == current_user.id,
        Address.is_default == True
    ).first()
    
    if not address:
        address = db.query(Address).filter(
            Address.user_id == current_user.id
        ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="没有收货地址")
    
    return AddressResponse.model_validate(address)

@router.get("/{address_id}", response_model=AddressResponse)
def get_address(
    address_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    return AddressResponse.model_validate(address)

@router.post("/", response_model=AddressResponse)
def create_address(
    address_data: AddressCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if address_data.is_default:
        db.query(Address).filter(
            Address.user_id == current_user.id,
            Address.is_default == True
        ).update({"is_default": False})
    
    new_address = Address(
        user_id=current_user.id,
        name=address_data.name,
        phone=address_data.phone,
        province=address_data.province,
        city=address_data.city,
        district=address_data.district,
        detail=address_data.detail,
        is_default=address_data.is_default
    )
    
    db.add(new_address)
    db.commit()
    db.refresh(new_address)
    
    return AddressResponse.model_validate(new_address)

@router.put("/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: int,
    address_data: AddressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    if address_data.is_default:
        db.query(Address).filter(
            Address.user_id == current_user.id,
            Address.is_default == True,
            Address.id != address_id
        ).update({"is_default": False})
    
    update_data = address_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(address, key, value)
    
    db.commit()
    db.refresh(address)
    
    return AddressResponse.model_validate(address)

@router.delete("/{address_id}")
def delete_address(
    address_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    db.delete(address)
    db.commit()
    
    return {"message": "地址已删除"}

@router.put("/{address_id}/default")
def set_default_address(
    address_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")
    
    db.query(Address).filter(
        Address.user_id == current_user.id,
        Address.is_default == True
    ).update({"is_default": False})
    
    address.is_default = True
    db.commit()
    
    return {"message": "已设为默认地址"}
