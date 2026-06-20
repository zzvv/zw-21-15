from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import ScheduleNotification
from app.schemas.schemas import ScheduleNotificationOut
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[ScheduleNotificationOut])
def list_notifications(
    schedule_id: Optional[int] = None,
    recipient_role: Optional[str] = None,
    status: Optional[str] = None,
    notification_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(ScheduleNotification)
    if schedule_id: q = q.filter(ScheduleNotification.schedule_id == schedule_id)
    if recipient_role: q = q.filter(ScheduleNotification.recipient_role == recipient_role)
    if status: q = q.filter(ScheduleNotification.status == status)
    if notification_type: q = q.filter(ScheduleNotification.notification_type == notification_type)
    return q.order_by(ScheduleNotification.created_at.desc()).all()

@router.get("/{nid}", response_model=ScheduleNotificationOut)
def get_notification(nid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    notification = db.query(ScheduleNotification).filter(ScheduleNotification.id == nid).first()
    if not notification:
        raise HTTPException(status_code=404, detail="通知记录不存在")
    return notification

@router.get("/schedule/{sid}", response_model=List[ScheduleNotificationOut])
def get_notifications_by_schedule(sid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    notifications = db.query(ScheduleNotification).filter(ScheduleNotification.schedule_id == sid).order_by(ScheduleNotification.created_at.desc()).all()
    return notifications

@router.get("/stats")
def get_notification_stats(db: Session = Depends(get_db), _=require_role("admin", "manager")):
    total = db.query(ScheduleNotification).count()
    sent = db.query(ScheduleNotification).filter(ScheduleNotification.status == 'sent').count()
    failed = db.query(ScheduleNotification).filter(ScheduleNotification.status == 'failed').count()
    pending = db.query(ScheduleNotification).filter(ScheduleNotification.status == 'pending').count()
    return {
        "total": total,
        "sent": sent,
        "failed": failed,
        "pending": pending,
        "success_rate": round(sent / total * 100, 2) if total > 0 else 0
    }