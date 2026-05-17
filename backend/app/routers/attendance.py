# 考勤路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/attendance_service.py。
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.attendance import (
    AttendanceCorrectRequest,
    AttendanceDailyListResponse,
    AttendanceDailyResponse,
    AttendanceRuleCreate,
    AttendanceRuleListResponse,
    AttendanceRuleResponse,
    ClockRecordResponse,
    ClockRequest,
    MyAttendanceResponse,
)
from app.services.attendance_service import clock, correct_daily, get_daily_list, get_my_attendance, get_rules, save_rule

router = APIRouter(prefix="/api/attendance", tags=["考勤"])


@router.get("/rules", response_model=AttendanceRuleListResponse)
def rules_api(
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AttendanceRuleListResponse:
    return get_rules(db, status_value, page, page_size)


@router.post("/rules", response_model=AttendanceRuleResponse)
def save_rule_api(
    payload: AttendanceRuleCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AttendanceRuleResponse:
    return save_rule(db, payload)


@router.post("/clock", response_model=ClockRecordResponse)
def clock_api(
    payload: ClockRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ClockRecordResponse:
    return clock(db, current_user.employee_id, payload.clock_type)


@router.get("/my", response_model=MyAttendanceResponse)
def my_attendance_api(
    month: str,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MyAttendanceResponse:
    return get_my_attendance(db, current_user.employee_id, month)


@router.get("/daily", response_model=AttendanceDailyListResponse)
def daily_list_api(
    dept_id: int | None = Query(default=None, alias="deptId"),
    employee_id: int | None = Query(default=None, alias="employeeId"),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AttendanceDailyListResponse:
    return get_daily_list(db, dept_id, employee_id, start_date, end_date, page, page_size)


@router.put("/daily/{daily_id}/correct", response_model=AttendanceDailyResponse)
def correct_daily_api(
    daily_id: int,
    payload: AttendanceCorrectRequest,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AttendanceDailyResponse:
    return correct_daily(db, daily_id, payload.status)
