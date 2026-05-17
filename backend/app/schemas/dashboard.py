# 工作台数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import date, datetime

from pydantic import BaseModel, Field


class AttendanceToday(BaseModel):
    id: int
    attendance_date: date = Field(alias="attendanceDate")
    status: str
    on_duty_time: datetime | None = Field(default=None, alias="onDutyTime")
    off_duty_time: datetime | None = Field(default=None, alias="offDutyTime")


class NoticeItem(BaseModel):
    id: int
    title: str
    notice_type: str = Field(alias="noticeType")
    publish_at: datetime | None = Field(alias="publishAt")


class DashboardOverviewResponse(BaseModel):
    todo_count: int = Field(alias="todoCount")
    approval_count: int = Field(alias="approvalCount")
    attendance_today: AttendanceToday | None = Field(alias="attendanceToday")
    notice_list: list[NoticeItem] = Field(alias="noticeList")


class TodoItem(BaseModel):
    id: int
    title: str
    biz_type: str = Field(alias="bizType")
    biz_id: int = Field(alias="bizId")
    priority: str
    status: str
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")


class TodoListResponse(BaseModel):
    todo_list: list[TodoItem] = Field(alias="todoList")
    total: int
