# 工作台服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import ApprovalInstance, AttendanceDaily, NoticeAnnouncement, SysTodo
from app.schemas.dashboard import AttendanceToday, DashboardOverviewResponse, NoticeItem, TodoItem, TodoListResponse


def get_dashboard_overview(db: Session, employee_id: int) -> DashboardOverviewResponse:
    todo_count = db.scalar(
        select(func.count()).select_from(SysTodo).where(
            SysTodo.employee_id == employee_id,
            SysTodo.status == "PENDING",
        )
    ) or 0

    approval_count = db.scalar(
        select(func.count()).select_from(ApprovalInstance).where(
            ApprovalInstance.applicant_id == employee_id,
            ApprovalInstance.status == "PROCESSING",
            ApprovalInstance.deleted == 0,
        )
    ) or 0

    attendance = db.scalar(
        select(AttendanceDaily).where(
            AttendanceDaily.employee_id == employee_id,
            AttendanceDaily.attendance_date == date.today(),
        )
    )

    notices = db.scalars(
        select(NoticeAnnouncement)
        .where(
            NoticeAnnouncement.status == "PUBLISHED",
            NoticeAnnouncement.deleted == 0,
        )
        .order_by(NoticeAnnouncement.publish_at.desc())
        .limit(5)
    ).all()

    return DashboardOverviewResponse(
        todoCount=todo_count,
        approvalCount=approval_count,
        attendanceToday=(
            AttendanceToday(
                id=attendance.id,
                attendanceDate=attendance.attendance_date,
                status=attendance.status,
                onDutyTime=attendance.on_duty_time,
                offDutyTime=attendance.off_duty_time,
            )
            if attendance
            else None
        ),
        noticeList=[
            NoticeItem(
                id=notice.id,
                title=notice.title,
                noticeType=notice.notice_type,
                publishAt=notice.publish_at,
            )
            for notice in notices
        ],
    )


def get_todos(db: Session, employee_id: int, page: int, page_size: int, status: str | None) -> TodoListResponse:
    conditions = [SysTodo.employee_id == employee_id]
    if status:
        conditions.append(SysTodo.status == status)

    total = db.scalar(select(func.count()).select_from(SysTodo).where(*conditions)) or 0
    rows = db.scalars(
        select(SysTodo)
        .where(*conditions)
        .order_by(SysTodo.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return TodoListResponse(
        todoList=[
            TodoItem(
                id=row.id,
                title=row.title,
                bizType=row.biz_type,
                bizId=row.biz_id,
                priority=row.priority,
                status=row.status,
                createdAt=row.created_at,
                updatedAt=row.updated_at,
            )
            for row in rows
        ],
        total=total,
    )


def mark_todo_done(db: Session, todo_id: int, employee_id: int) -> bool:
    todo = db.get(SysTodo, todo_id)
    if not todo or todo.employee_id != employee_id:
        return False

    todo.status = "DONE"
    db.commit()
    return True
