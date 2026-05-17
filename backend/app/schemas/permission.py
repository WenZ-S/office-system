# 权限数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    employee_id: int = Field(alias="employeeId")
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=6, max_length=100)
    status: str = "ACTIVE"


class UserUpdate(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    status: str


class UserPasswordReset(BaseModel):
    password: str = Field(min_length=6, max_length=100)


class UserRoleAssign(BaseModel):
    role_ids: list[int] = Field(alias="roleIds")


class UserResponse(BaseModel):
    id: int
    employee_id: int = Field(alias="employeeId")
    username: str
    status: str


class UserListResponse(BaseModel):
    user_list: list[UserResponse] = Field(alias="userList")
    total: int


class RoleCreate(BaseModel):
    role_name: str = Field(alias="roleName", min_length=1, max_length=100)
    role_code: str = Field(alias="roleCode", min_length=1, max_length=100)
    data_scope: str = Field(alias="dataScope")
    status: str = "ACTIVE"


class RoleUpdate(BaseModel):
    role_name: str = Field(alias="roleName", min_length=1, max_length=100)
    data_scope: str = Field(alias="dataScope")
    status: str


class RoleMenuAssign(BaseModel):
    menu_ids: list[int] = Field(alias="menuIds")


class RoleResponse(BaseModel):
    id: int
    role_name: str = Field(alias="roleName")
    role_code: str = Field(alias="roleCode")
    data_scope: str = Field(alias="dataScope")
    status: str


class RoleListResponse(BaseModel):
    role_list: list[RoleResponse] = Field(alias="roleList")
    total: int


class MenuTreeNode(BaseModel):
    id: int
    parent_id: int = Field(alias="parentId")
    menu_name: str = Field(alias="menuName")
    menu_code: str = Field(alias="menuCode")
    menu_type: str = Field(alias="menuType")
    path: str | None = None
    component: str | None = None
    children: list["MenuTreeNode"] = []


class MenuTreeResponse(BaseModel):
    menu_tree: list[MenuTreeNode] = Field(alias="menuTree")
