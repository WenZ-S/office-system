# 报表路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/report_service.py。
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_roles
from app.models.entities import SysUser
from app.schemas.report import ApprovalStatsResponse, AssetStatsResponse, AttendanceStatsResponse, EmployeeStatsResponse
from app.services.report_service import approval_stats, asset_stats, attendance_stats, employee_stats

router = APIRouter(prefix="/api/reports", tags=["报表"])


@router.get("/employees", response_model=EmployeeStatsResponse)
def employee_stats_api(
    dept_id: int | None = Query(default=None, alias="deptId"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeStatsResponse:
    return employee_stats(db, dept_id)


@router.get("/attendance", response_model=AttendanceStatsResponse)
def attendance_stats_api(
    month: str,
    dept_id: int | None = Query(default=None, alias="deptId"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AttendanceStatsResponse:
    return attendance_stats(db, dept_id, month)


@router.get("/approvals", response_model=ApprovalStatsResponse)
def approval_stats_api(
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    type_id: int | None = Query(default=None, alias="typeId"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN", "FINANCE")),
    db: Session = Depends(get_db),
) -> ApprovalStatsResponse:
    return approval_stats(db, start_date, end_date, type_id)


@router.get("/assets", response_model=AssetStatsResponse)
def asset_stats_api(
    dept_id: int | None = Query(default=None, alias="deptId"),
    asset_type: str | None = Query(default=None, alias="assetType"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AssetStatsResponse:
    return asset_stats(db, dept_id, asset_type)
