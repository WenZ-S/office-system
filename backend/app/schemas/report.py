# 报表数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from pydantic import BaseModel


class EmployeeStatsResponse(BaseModel):
    total: int
    active: int
    resigned: int
    disabled: int
    by_dept: list[dict]


class AttendanceStatsResponse(BaseModel):
    total: int
    by_status: list[dict]


class ApprovalStatsResponse(BaseModel):
    total: int
    by_status: list[dict]


class AssetStatsResponse(BaseModel):
    total: int
    by_status: list[dict]
    by_type: list[dict]
