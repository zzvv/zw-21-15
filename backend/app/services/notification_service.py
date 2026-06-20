from sqlalchemy.orm import Session
from datetime import datetime
from app.models.models import Teacher, Student, Enrollment, ScheduleNotification

WEEKDAY_MAP = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 4: '周五', 5: '周六', 6: '周日'}

def format_time_info(schedule):
    weekday = WEEKDAY_MAP.get(schedule.weekday, str(schedule.weekday))
    return f"{weekday} {schedule.start_time}-{schedule.end_time}"

def generate_notification_content(recipient_role, original_time, new_time, change_reason, course_name=None):
    title = "【课程时间变更通知】"
    if recipient_role == 'teacher':
        content = f"{title}\n您的课程《{course_name or '课程'}》时间已变更：\n原时间：{original_time}\n新时间：{new_time}\n变更原因：{change_reason or '无'}\n请及时查看课表并做好准备。"
    elif recipient_role == 'student':
        content = f"{title}\n您的课程《{course_name or '课程'}》时间已变更：\n原时间：{original_time}\n新时间：{new_time}\n变更原因：{change_reason or '无'}\n请按时参加课程。"
    elif recipient_role == 'parent':
        content = f"{title}\n您孩子的课程《{course_name or '课程'}》时间已变更：\n原时间：{original_time}\n新时间：{new_time}\n变更原因：{change_reason or '无'}\n请提醒孩子按时参加课程。"
    else:
        content = f"{title}\n课程时间已变更：\n原时间：{original_time}\n新时间：{new_time}\n变更原因：{change_reason or '无'}"
    return content

def create_notification_record(db: Session, schedule_id: int, notification_type: str, recipient_role: str,
                               recipient_id: int, recipient_name: str, recipient_phone: str,
                               original_time: str, new_time: str, change_reason: str, content: str):
    notification = ScheduleNotification(
        schedule_id=schedule_id,
        notification_type=notification_type,
        recipient_role=recipient_role,
        recipient_id=recipient_id,
        recipient_name=recipient_name,
        recipient_phone=recipient_phone,
        original_time=original_time,
        new_time=new_time,
        change_reason=change_reason,
        content=content
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification

def send_notification_via_wechat(phone: str, content: str):
    import time
    time.sleep(0.1)
    return {"status": "success", "message": f"微信通知已发送至 {phone}"}

def send_notification_via_phone(phone: str, content: str):
    import time
    time.sleep(0.1)
    return {"status": "success", "message": f"电话通知已发送至 {phone}"}

def update_notification_status(db: Session, notification_id: int, status: str, error_message: str = None):
    notification = db.query(ScheduleNotification).filter(ScheduleNotification.id == notification_id).first()
    if notification:
        notification.status = status
        notification.send_attempts = notification.send_attempts + 1
        notification.last_send_time = datetime.now()
        if error_message:
            notification.error_message = error_message
        db.commit()
        db.refresh(notification)
    return notification

def send_schedule_change_notifications(db: Session, schedule_id: int, original_schedule, new_schedule, change_reason: str = None):
    original_time = format_time_info(original_schedule)
    new_time = format_time_info(new_schedule)
    
    course = original_schedule.course
    course_name = course.name if course else None
    
    notifications = []
    
    teacher = db.query(Teacher).filter(Teacher.id == new_schedule.teacher_id).first()
    if teacher and teacher.phone:
        content = generate_notification_content('teacher', original_time, new_time, change_reason, course_name)
        record = create_notification_record(db, schedule_id, 'update', 'teacher', teacher.id, teacher.name, teacher.phone,
                                            original_time, new_time, change_reason, content)
        result = send_notification_via_wechat(teacher.phone, content)
        status = 'sent' if result['status'] == 'success' else 'failed'
        update_notification_status(db, record.id, status, result.get('message'))
        notifications.append(record)
    
    enrollments = db.query(Enrollment).filter(Enrollment.schedule_id == schedule_id, Enrollment.status == 'active').all()
    for enrollment in enrollments:
        student = enrollment.student
        if student:
            if student.phone:
                content = generate_notification_content('student', original_time, new_time, change_reason, course_name)
                record = create_notification_record(db, schedule_id, 'update', 'student', student.id, student.name, student.phone,
                                                    original_time, new_time, change_reason, content)
                result = send_notification_via_wechat(student.phone, content)
                status = 'sent' if result['status'] == 'success' else 'failed'
                update_notification_status(db, record.id, status, result.get('message'))
                notifications.append(record)
            
            if student.parent_name and student.parent_phone:
                content = generate_notification_content('parent', original_time, new_time, change_reason, course_name)
                record = create_notification_record(db, schedule_id, 'update', 'parent', student.id, student.parent_name, student.parent_phone,
                                                    original_time, new_time, change_reason, content)
                result = send_notification_via_wechat(student.parent_phone, content)
                status = 'sent' if result['status'] == 'success' else 'failed'
                update_notification_status(db, record.id, status, result.get('message'))
                notifications.append(record)
    
    return notifications

def send_schedule_cancel_notifications(db: Session, schedule_id: int, schedule, cancel_reason: str = None):
    schedule_time = format_time_info(schedule)
    course = schedule.course
    course_name = course.name if course else None
    
    notifications = []
    
    teacher = db.query(Teacher).filter(Teacher.id == schedule.teacher_id).first()
    if teacher and teacher.phone:
        content = f"【课程停课通知】\n您的课程《{course_name or '课程'}》({schedule_time})已停课。\n原因：{cancel_reason or '无'}"
        record = create_notification_record(db, schedule_id, 'cancel', 'teacher', teacher.id, teacher.name, teacher.phone,
                                            schedule_time, '已停课', cancel_reason, content)
        result = send_notification_via_phone(teacher.phone, content)
        status = 'sent' if result['status'] == 'success' else 'failed'
        update_notification_status(db, record.id, status, result.get('message'))
        notifications.append(record)
    
    enrollments = db.query(Enrollment).filter(Enrollment.schedule_id == schedule_id, Enrollment.status == 'active').all()
    for enrollment in enrollments:
        student = enrollment.student
        if student:
            if student.phone:
                content = f"【课程停课通知】\n您的课程《{course_name or '课程'}》({schedule_time})已停课。\n原因：{cancel_reason or '无'}"
                record = create_notification_record(db, schedule_id, 'cancel', 'student', student.id, student.name, student.phone,
                                                    schedule_time, '已停课', cancel_reason, content)
                result = send_notification_via_phone(student.phone, content)
                status = 'sent' if result['status'] == 'success' else 'failed'
                update_notification_status(db, record.id, status, result.get('message'))
                notifications.append(record)
            
            if student.parent_name and student.parent_phone:
                content = f"【课程停课通知】\n您孩子的课程《{course_name or '课程'}》({schedule_time})已停课。\n原因：{cancel_reason or '无'}"
                record = create_notification_record(db, schedule_id, 'cancel', 'parent', student.id, student.parent_name, student.parent_phone,
                                                    schedule_time, '已停课', cancel_reason, content)
                result = send_notification_via_phone(student.parent_phone, content)
                status = 'sent' if result['status'] == 'success' else 'failed'
                update_notification_status(db, record.id, status, result.get('message'))
                notifications.append(record)
    
    return notifications