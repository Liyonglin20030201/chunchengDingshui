from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Announcement
from app.schemas import AnnouncementResponse

router = APIRouter()

@router.get("/", response_model=List[AnnouncementResponse])
def get_announcements(db: Session = Depends(get_db)):
    announcements = db.query(Announcement).filter(
        Announcement.is_active == True
    ).order_by(Announcement.sort_order.asc()).all()
    return [AnnouncementResponse.model_validate(a) for a in announcements]

@router.get("/{announcement_id}", response_model=AnnouncementResponse)
def get_announcement(announcement_id: int, db: Session = Depends(get_db)):
    announcement = db.query(Announcement).filter(
        Announcement.id == announcement_id,
        Announcement.is_active == True
    ).first()
    
    if not announcement:
        raise HTTPException(status_code=404, detail="公告不存在")
    
    return AnnouncementResponse.model_validate(announcement)
