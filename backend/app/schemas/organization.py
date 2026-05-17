# 组织架构数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from pydantic import BaseModel, Field


class DepartmentBase(BaseModel):
    parent_id: int = Field(alias="parentId", ge=0)
    dept_name: str = Field(alias="deptName", min_length=1, max_length=100)
    dept_code: str = Field(alias="deptCode", min_length=1, max_length=50)
    leader_id: int | None = Field(default=None, alias="leaderId")
    status: str = "ACTIVE"


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(DepartmentBase):
    pass


class DepartmentResponse(BaseModel):
    id: int
    parent_id: int = Field(alias="parentId")
    dept_name: str = Field(alias="deptName")
    dept_code: str = Field(alias="deptCode")
    leader_id: int | None = Field(alias="leaderId")
    status: str


class DepartmentTreeNode(DepartmentResponse):
    children: list["DepartmentTreeNode"] = []


class DepartmentTreeResponse(BaseModel):
    department_tree: list[DepartmentTreeNode] = Field(alias="departmentTree")


class PositionBase(BaseModel):
    dept_id: int = Field(alias="deptId")
    position_name: str = Field(alias="positionName", min_length=1, max_length=100)
    position_code: str = Field(alias="positionCode", min_length=1, max_length=50)
    status: str = "ACTIVE"


class PositionCreate(PositionBase):
    pass


class PositionUpdate(PositionBase):
    pass


class PositionResponse(BaseModel):
    id: int
    dept_id: int = Field(alias="deptId")
    position_name: str = Field(alias="positionName")
    position_code: str = Field(alias="positionCode")
    status: str


class PositionListResponse(BaseModel):
    position_list: list[PositionResponse] = Field(alias="positionList")
    total: int
