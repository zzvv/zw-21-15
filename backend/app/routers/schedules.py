from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import CourseSchedule
from app.schemas.schemas import CourseScheduleOut, CourseScheduleCreate, ScheduleChangeRequest
from app.routers.auth import get_current_user, require_role
from app.services.notification_service import send_schedule_change_notifications, send_schedule_cancel_notifications
from pydantic import BaseModel

class ScheduleCancelRequest(BaseModel):
    reason: Optional[str] = None

router = APIRouter()

@router.get("", response_model=List[CourseScheduleOut])
def list_schedules(teacher_id: Optional[int] = None, classroom_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(CourseSchedule).filter(CourseSchedule.is_active == True)
    if teacher_id: q = q.filter(CourseSchedule.teacher_id == teacher_id)
    if classroom_id: q = q.filter(CourseSchedule.classroom_id == classroom_id)
    return q.order_by(CourseSchedule.weekday, CourseSchedule.start_time).all()

@router.post("", response_model=CourseScheduleOut)
def create_schedule(data: CourseScheduleCreate, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    s = CourseSchedule(**data.dict()); db.add(s); db.commit(); db.refresh(s); return s

@router.put("/{sid}", response_model=CourseScheduleOut)
def update_schedule(sid: int, data: ScheduleChangeRequest, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    s = db.query(CourseSchedule).filter(CourseSchedule.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="排课不存在")
    
    original_data = CourseSchedule(
        id=s.id, course_id=s.course_id, classroom_id=s.classroom_id, teacher_id=s.teacher_id,
        weekday=s.weekday, start_time=s.start_time, end_time=s.end_time,
        start_date=s.start_date, end_date=s.end_date, is_active=s.is_active,
        created_at=s.created_at
    )
    original_data.course = s.course
    
    data_dict = data.dict(exclude={'change_reason'})
    for k, v in data_dict.items(): setattr(s, k, v)
    db.commit(); db.refresh(s)
    
    send_schedule_change_notifications(db, sid, original_data, s, data.change_reason)
    
    return s

@router.delete("/{sid}")
def delete_schedule(sid: int, data: ScheduleCancelRequest = None, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    s = db.query(CourseSchedule).filter(CourseSchedule.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="排课不存在")
    
    reason = data.reason if data else None
    send_schedule_cancel_notifications(db, sid, s, reason)
    
    s.is_active = False; db.commit()
    return {"message": "排课已禁用"}
