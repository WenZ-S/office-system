# 考勤数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import date, datetime, time
from typing import Any

from pydantic import BaseModel, Field


class AttendanceRuleCreate(BaseModel):
    rule_name: str = Field(alias="ruleName", min_length=1, max_length=100)
    work_days: str = Field(alias="workDays", min_length=1, max_length=50)
    work_start_time: time = Field(alias="workStartTime")
    work_end_time: time = Field(alias="workEndTime")
    dept_scope: list[int] | dict[str, Any] | None = Field(default=None, alias="deptScope")
    status: str = "ACTIVE"


class AttendanceRuleResponse(BaseModel):
    id: int
    rule_name: str = Field(alias="ruleName")
    work_days: str = Field(alias="workDays")
    work_start_time: time = Field(alias="workStartTime")
    work_end_time: time = Field(alias="workEndTime")
    dept_scope: list[int] | dict[str, Any] | None = Field(alias="deptScope")
    status: str


class AttendanceRuleListResponse(BaseModel):
    rule_list: list[AttendanceRuleResponse] = Field(alias="ruleList")
    total: int


class ClockRequest(BaseModel):
    clock_type: str = Field(alias="clockType")
    location: str | None = None


class ClockRecordResponse(BaseModel):
    id: int
    employee_id: int = Field(alias="employeeId")
    clock_date: date = Field(alias="clockDate")
    clock_time: datetime = Field(alias="clockTime")
    clock_type: str = Field(alias="clockType")


class AttendanceDailyResponse(BaseModel):
    id: int
    employee_id: int = Field(alias="employeeId")
    dept_id: int = Field(alias="deptId")
    attendance_date: date = Field(alias="attendanceDate")
    on_duty_time: datetime | None = Field(alias="onDutyTime")
    off_duty_time: datetime | None = Field(alias="offDutyTime")
    status: str


class MyAttendanceResponse(BaseModel):
    daily_list: list[AttendanceDailyResponse] = Field(alias="dailyList")


class AttendanceDailyListResponse(BaseModel):
    daily_list: list[AttendanceDailyResponse] = Field(alias="dailyList")
    total: int


class AttendanceCorrectRequest(BaseModel):
    status: str
    reason: str | None = None
