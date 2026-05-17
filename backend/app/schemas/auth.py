# 认证数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import date

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=100)


class PasswordChangeRequest(BaseModel):
    old_password: str = Field(alias="oldPassword", min_length=1, max_length=100)
    new_password: str = Field(alias="newPassword", min_length=6, max_length=100)


class UserInfo(BaseModel):
    id: int
    employee_id: int = Field(alias="employeeId")
    username: str
    real_name: str = Field(alias="realName")
    employee_no: str = Field(alias="employeeNo")
    mobile: str
    email: str | None = None
    dept_id: int = Field(alias="deptId")
    position_id: int = Field(alias="positionId")
    entry_date: date = Field(alias="entryDate")
    status: str


class RoleInfo(BaseModel):
    id: int
    role_name: str = Field(alias="roleName")
    role_code: str = Field(alias="roleCode")
    data_scope: str = Field(alias="dataScope")


class PermissionInfo(BaseModel):
    id: int
    parent_id: int = Field(alias="parentId")
    menu_name: str = Field(alias="menuName")
    menu_code: str = Field(alias="menuCode")
    menu_type: str = Field(alias="menuType")
    path: str | None = None
    component: str | None = None


class LoginResponse(BaseModel):
    token: str
    user_info: UserInfo = Field(alias="userInfo")


class CurrentUserResponse(BaseModel):
    user_info: UserInfo = Field(alias="userInfo")
    roles: list[RoleInfo]
    permissions: list[PermissionInfo]
