# 系统管理数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import datetime

from pydantic import BaseModel, Field


class DictTypeResponse(BaseModel):
    id: int
    dict_name: str = Field(alias="dictName")
    dict_code: str = Field(alias="dictCode")
    status: str


class DictTypeListResponse(BaseModel):
    type_list: list[DictTypeResponse] = Field(alias="typeList")
    total: int


class DictItemCreate(BaseModel):
    item_label: str = Field(alias="itemLabel")
    item_value: str = Field(alias="itemValue")
    sort_order: int = Field(default=0, alias="sortOrder")
    status: str = "ACTIVE"


class DictItemResponse(BaseModel):
    id: int
    dict_type_id: int = Field(alias="dictTypeId")
    item_label: str = Field(alias="itemLabel")
    item_value: str = Field(alias="itemValue")
    sort_order: int = Field(alias="sortOrder")
    status: str


class DictItemListResponse(BaseModel):
    item_list: list[DictItemResponse] = Field(alias="itemList")


class ConfigResponse(BaseModel):
    id: int
    config_key: str = Field(alias="configKey")
    config_value: str | None = Field(alias="configValue")
    config_name: str = Field(alias="configName")


class ConfigListResponse(BaseModel):
    config_list: list[ConfigResponse] = Field(alias="configList")


class ConfigUpdate(BaseModel):
    config_value: str | None = Field(alias="configValue")


class OperationLogResponse(BaseModel):
    id: int
    user_id: int | None = Field(alias="userId")
    employee_id: int | None = Field(alias="employeeId")
    module_name: str = Field(alias="moduleName")
    operation_type: str = Field(alias="operationType")
    operated_at: datetime = Field(alias="operatedAt")


class OperationLogListResponse(BaseModel):
    log_list: list[OperationLogResponse] = Field(alias="logList")
    total: int


class LoginLogResponse(BaseModel):
    id: int
    username: str
    user_id: int | None = Field(alias="userId")
    login_result: str = Field(alias="loginResult")
    logged_at: datetime = Field(alias="loggedAt")


class LoginLogListResponse(BaseModel):
    log_list: list[LoginLogResponse] = Field(alias="logList")
    total: int
