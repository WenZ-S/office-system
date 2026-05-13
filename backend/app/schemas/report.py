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
