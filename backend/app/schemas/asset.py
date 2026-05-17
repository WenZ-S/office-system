# 资产数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import datetime

from pydantic import BaseModel, Field


class AssetCreate(BaseModel):
    asset_no: str = Field(alias="assetNo", min_length=1, max_length=50)
    asset_name: str = Field(alias="assetName", min_length=1, max_length=200)
    asset_type: str = Field(alias="assetType", min_length=1, max_length=50)
    status: str = "IDLE"
    dept_id: int | None = Field(default=None, alias="deptId")


class AssetUpdate(BaseModel):
    asset_name: str = Field(alias="assetName", min_length=1, max_length=200)
    asset_type: str = Field(alias="assetType", min_length=1, max_length=50)
    status: str
    dept_id: int | None = Field(default=None, alias="deptId")
    responsible_employee_id: int | None = Field(default=None, alias="responsibleEmployeeId")


class AssetActionRequest(BaseModel):
    employee_id: int | None = Field(default=None, alias="employeeId")
    dept_id: int | None = Field(default=None, alias="deptId")
    reason: str | None = None


class AssetResponse(BaseModel):
    id: int
    asset_no: str = Field(alias="assetNo")
    asset_name: str = Field(alias="assetName")
    asset_type: str = Field(alias="assetType")
    status: str
    responsible_employee_id: int | None = Field(alias="responsibleEmployeeId")
    dept_id: int | None = Field(alias="deptId")


class AssetListResponse(BaseModel):
    asset_list: list[AssetResponse] = Field(alias="assetList")
    total: int


class AssetRecordResponse(BaseModel):
    id: int
    asset_id: int = Field(alias="assetId")
    operation_type: str = Field(alias="operationType")
    before_status: str | None = Field(alias="beforeStatus")
    after_status: str = Field(alias="afterStatus")
    employee_id: int | None = Field(alias="employeeId")
    operated_by: int = Field(alias="operatedBy")
    operated_at: datetime = Field(alias="operatedAt")


class AssetDetailResponse(BaseModel):
    asset: AssetResponse
    records: list[AssetRecordResponse]


class AssetCheckCreate(BaseModel):
    check_name: str = Field(alias="checkName", min_length=1, max_length=200)
    dept_id: int = Field(alias="deptId")


class AssetCheckResponse(BaseModel):
    id: int
    check_no: str = Field(alias="checkNo")
    check_name: str = Field(alias="checkName")
    dept_id: int = Field(alias="deptId")
    status: str


class AssetCheckListResponse(BaseModel):
    check_list: list[AssetCheckResponse] = Field(alias="checkList")
    total: int


class AssetCheckDetailPayload(BaseModel):
    asset_id: int = Field(alias="assetId")
    actual_status: str = Field(alias="actualStatus")
    result: str


class AssetCheckDetailsSubmit(BaseModel):
    details: list[AssetCheckDetailPayload]
