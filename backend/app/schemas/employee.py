# 员工数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import date

from pydantic import BaseModel, EmailStr, Field


class EmployeeCreate(BaseModel):
    employee_no: str = Field(alias="employeeNo", min_length=1, max_length=50)
    real_name: str = Field(alias="realName", min_length=1, max_length=100)
    mobile: str = Field(min_length=1, max_length=30)
    email: EmailStr | None = None
    dept_id: int = Field(alias="deptId")
    position_id: int = Field(alias="positionId")
    entry_date: date = Field(alias="entryDate")


class EmployeeUpdate(BaseModel):
    real_name: str = Field(alias="realName", min_length=1, max_length=100)
    mobile: str = Field(min_length=1, max_length=30)
    email: EmailStr | None = None
    dept_id: int = Field(alias="deptId")
    position_id: int = Field(alias="positionId")
    status: str


class EmployeeResignRequest(BaseModel):
    leave_date: date = Field(alias="leaveDate")


class EmployeeResponse(BaseModel):
    id: int
    employee_no: str = Field(alias="employeeNo")
    real_name: str = Field(alias="realName")
    mobile: str
    email: str | None
    dept_id: int = Field(alias="deptId")
    position_id: int = Field(alias="positionId")
    entry_date: date = Field(alias="entryDate")
    leave_date: date | None = Field(default=None, alias="leaveDate")
    employee_status: str = Field(alias="employeeStatus")


class EmployeeDetailResponse(BaseModel):
    employee: EmployeeResponse


class EmployeeListResponse(BaseModel):
    employee_list: list[EmployeeResponse] = Field(alias="employeeList")
    total: int


class EmployeeImportResponse(BaseModel):
    total: int
    success: int
    failed: int
    errors: list[str]
