# 报表服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import ApprovalInstance, AssetInfo, AttendanceDaily, OrgDepartment, OrgEmployee
from app.schemas.report import ApprovalStatsResponse, AssetStatsResponse, AttendanceStatsResponse, EmployeeStatsResponse


def employee_stats(db: Session, dept_id: int | None) -> EmployeeStatsResponse:
    conditions = [OrgEmployee.deleted == 0]
    if dept_id:
        conditions.append(OrgEmployee.dept_id == dept_id)

    total = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions)) or 0
    active = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions, OrgEmployee.employee_status == "ACTIVE")) or 0
    resigned = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions, OrgEmployee.employee_status == "RESIGNED")) or 0
    disabled = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions, OrgEmployee.employee_status == "DISABLED")) or 0
    by_dept_rows = db.execute(
        select(OrgEmployee.dept_id, OrgDepartment.dept_name, func.count())
        .join(OrgDepartment, OrgDepartment.id == OrgEmployee.dept_id)
        .where(*conditions)
        .group_by(OrgEmployee.dept_id, OrgDepartment.dept_name)
    ).all()
    return EmployeeStatsResponse(
        total=total,
        active=active,
        resigned=resigned,
        disabled=disabled,
        by_dept=[{"deptId": row[0], "deptName": row[1], "count": row[2]} for row in by_dept_rows],
    )


def attendance_stats(db: Session, dept_id: int | None, month: str) -> AttendanceStatsResponse:
    start = date.fromisoformat(f"{month}-01")
    end = date(start.year + 1, 1, 1) if start.month == 12 else date(start.year, start.month + 1, 1)
    conditions = [AttendanceDaily.attendance_date >= start, AttendanceDaily.attendance_date < end]
    if dept_id:
        conditions.append(AttendanceDaily.dept_id == dept_id)

    total = db.scalar(select(func.count()).select_from(AttendanceDaily).where(*conditions)) or 0
    rows = db.execute(
        select(AttendanceDaily.status, func.count()).where(*conditions).group_by(AttendanceDaily.status)
    ).all()
    return AttendanceStatsResponse(total=total, by_status=[{"status": row[0], "count": row[1]} for row in rows])


def approval_stats(db: Session, start_date: date | None, end_date: date | None, type_id: int | None) -> ApprovalStatsResponse:
    conditions = [ApprovalInstance.deleted == 0]
    if start_date:
        conditions.append(ApprovalInstance.submitted_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        conditions.append(ApprovalInstance.submitted_at <= datetime.combine(end_date, datetime.max.time()))
    if type_id:
        conditions.append(ApprovalInstance.type_id == type_id)

    total = db.scalar(select(func.count()).select_from(ApprovalInstance).where(*conditions)) or 0
    rows = db.execute(
        select(ApprovalInstance.status, func.count()).where(*conditions).group_by(ApprovalInstance.status)
    ).all()
    return ApprovalStatsResponse(total=total, by_status=[{"status": row[0], "count": row[1]} for row in rows])


def asset_stats(db: Session, dept_id: int | None, asset_type: str | None) -> AssetStatsResponse:
    conditions = [AssetInfo.deleted == 0]
    if dept_id:
        conditions.append(AssetInfo.dept_id == dept_id)
    if asset_type:
        conditions.append(AssetInfo.asset_type == asset_type)

    total = db.scalar(select(func.count()).select_from(AssetInfo).where(*conditions)) or 0
    by_status_rows = db.execute(select(AssetInfo.status, func.count()).where(*conditions).group_by(AssetInfo.status)).all()
    by_type_rows = db.execute(select(AssetInfo.asset_type, func.count()).where(*conditions).group_by(AssetInfo.asset_type)).all()
    return AssetStatsResponse(
        total=total,
        by_status=[{"status": row[0], "count": row[1]} for row in by_status_rows],
        by_type=[{"assetType": row[0], "count": row[1]} for row in by_type_rows],
    )
