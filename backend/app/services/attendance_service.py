# 考勤服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import AttendanceClockRecord, AttendanceDaily, AttendanceRule, OrgEmployee
from app.schemas.attendance import (
    AttendanceDailyListResponse,
    AttendanceDailyResponse,
    AttendanceRuleCreate,
    AttendanceRuleListResponse,
    AttendanceRuleResponse,
    ClockRecordResponse,
    MyAttendanceResponse,
)


def _rule_response(row: AttendanceRule) -> AttendanceRuleResponse:
    return AttendanceRuleResponse(
        id=row.id,
        ruleName=row.rule_name,
        workDays=row.work_days,
        workStartTime=row.work_start_time,
        workEndTime=row.work_end_time,
        deptScope=row.dept_scope,
        status=row.status,
    )


def _daily_response(row: AttendanceDaily) -> AttendanceDailyResponse:
    return AttendanceDailyResponse(
        id=row.id,
        employeeId=row.employee_id,
        deptId=row.dept_id,
        attendanceDate=row.attendance_date,
        onDutyTime=row.on_duty_time,
        offDutyTime=row.off_duty_time,
        status=row.status,
    )


def _clock_response(row: AttendanceClockRecord) -> ClockRecordResponse:
    return ClockRecordResponse(
        id=row.id,
        employeeId=row.employee_id,
        clockDate=row.clock_date,
        clockTime=row.clock_time,
        clockType=row.clock_type,
    )


def get_rules(db: Session, status_value: str | None, page: int, page_size: int) -> AttendanceRuleListResponse:
    conditions = [AttendanceRule.deleted == 0]
    if status_value:
        conditions.append(AttendanceRule.status == status_value)

    total = db.scalar(select(func.count()).select_from(AttendanceRule).where(*conditions)) or 0
    rows = db.scalars(
        select(AttendanceRule)
        .where(*conditions)
        .order_by(AttendanceRule.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return AttendanceRuleListResponse(ruleList=[_rule_response(row) for row in rows], total=total)


def save_rule(db: Session, payload: AttendanceRuleCreate) -> AttendanceRuleResponse:
    rule = AttendanceRule(
        rule_name=payload.rule_name,
        work_days=payload.work_days,
        work_start_time=payload.work_start_time,
        work_end_time=payload.work_end_time,
        dept_scope=payload.dept_scope,
        status=payload.status,
        deleted=0,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return _rule_response(rule)


def clock(db: Session, employee_id: int, clock_type: str) -> ClockRecordResponse:
    if clock_type not in {"ON_DUTY", "OFF_DUTY"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="打卡类型不正确")

    employee = db.get(OrgEmployee, employee_id)
    if not employee or employee.deleted != 0 or employee.employee_status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="员工不可用")

    now = datetime.now()
    record = AttendanceClockRecord(
        employee_id=employee_id,
        clock_date=now.date(),
        clock_time=now,
        clock_type=clock_type,
        created_at=now,
    )
    db.add(record)

    daily = db.scalar(
        select(AttendanceDaily).where(
            AttendanceDaily.employee_id == employee_id,
            AttendanceDaily.attendance_date == now.date(),
        )
    )
    if not daily:
        daily = AttendanceDaily(
            employee_id=employee_id,
            dept_id=employee.dept_id,
            attendance_date=now.date(),
            on_duty_time=None,
            off_duty_time=None,
            status="NORMAL",
        )
        db.add(daily)

    if clock_type == "ON_DUTY":
        if not daily.on_duty_time or now < daily.on_duty_time:
            daily.on_duty_time = now
    else:
        if not daily.off_duty_time or now > daily.off_duty_time:
            daily.off_duty_time = now

    db.commit()
    db.refresh(record)
    return _clock_response(record)


def get_my_attendance(db: Session, employee_id: int, month: str) -> MyAttendanceResponse:
    start = date.fromisoformat(f"{month}-01")
    if start.month == 12:
        end = date(start.year + 1, 1, 1)
    else:
        end = date(start.year, start.month + 1, 1)

    rows = db.scalars(
        select(AttendanceDaily)
        .where(
            AttendanceDaily.employee_id == employee_id,
            AttendanceDaily.attendance_date >= start,
            AttendanceDaily.attendance_date < end,
        )
        .order_by(AttendanceDaily.attendance_date.desc())
    ).all()
    return MyAttendanceResponse(dailyList=[_daily_response(row) for row in rows])


def get_daily_list(
    db: Session,
    dept_id: int | None,
    employee_id: int | None,
    start_date: date | None,
    end_date: date | None,
    page: int,
    page_size: int,
) -> AttendanceDailyListResponse:
    conditions = []
    if dept_id:
        conditions.append(AttendanceDaily.dept_id == dept_id)
    if employee_id:
        conditions.append(AttendanceDaily.employee_id == employee_id)
    if start_date:
        conditions.append(AttendanceDaily.attendance_date >= start_date)
    if end_date:
        conditions.append(AttendanceDaily.attendance_date <= end_date)

    total = db.scalar(select(func.count()).select_from(AttendanceDaily).where(*conditions)) or 0
    rows = db.scalars(
        select(AttendanceDaily)
        .where(*conditions)
        .order_by(AttendanceDaily.attendance_date.desc(), AttendanceDaily.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return AttendanceDailyListResponse(dailyList=[_daily_response(row) for row in rows], total=total)


def correct_daily(db: Session, daily_id: int, status_value: str) -> AttendanceDailyResponse:
    daily = db.get(AttendanceDaily, daily_id)
    if not daily:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="考勤记录不存在")
    daily.status = status_value
    db.commit()
    db.refresh(daily)
    return _daily_response(daily)
