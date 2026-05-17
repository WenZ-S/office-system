# 审批数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ApprovalTypeCreate(BaseModel):
    type_name: str = Field(alias="typeName", min_length=1, max_length=100)
    type_code: str = Field(alias="typeCode", min_length=1, max_length=100)
    form_schema: dict[str, Any] | None = Field(default=None, alias="formSchema")
    flow_config: dict[str, Any] | None = Field(default=None, alias="flowConfig")
    status: str = "ACTIVE"


class ApprovalTypeUpdate(BaseModel):
    type_name: str = Field(alias="typeName", min_length=1, max_length=100)
    form_schema: dict[str, Any] | None = Field(default=None, alias="formSchema")
    flow_config: dict[str, Any] | None = Field(default=None, alias="flowConfig")
    status: str


class ApprovalTypeResponse(BaseModel):
    id: int
    type_name: str = Field(alias="typeName")
    type_code: str = Field(alias="typeCode")
    form_schema: dict[str, Any] | None = Field(alias="formSchema")
    flow_config: dict[str, Any] | None = Field(alias="flowConfig")
    status: str


class ApprovalTypeListResponse(BaseModel):
    type_list: list[ApprovalTypeResponse] = Field(alias="typeList")
    total: int


class ApprovalSubmit(BaseModel):
    type_id: int = Field(alias="typeId")
    title: str = Field(min_length=1, max_length=200)
    form_data: dict[str, Any] | None = Field(default=None, alias="formData")


class ApprovalResponse(BaseModel):
    id: int
    instance_no: str = Field(alias="instanceNo")
    type_id: int = Field(alias="typeId")
    applicant_id: int = Field(alias="applicantId")
    title: str
    form_data: dict[str, Any] | None = Field(alias="formData")
    status: str
    submitted_at: datetime | None = Field(alias="submittedAt")
    completed_at: datetime | None = Field(alias="completedAt")


class ApprovalListResponse(BaseModel):
    approval_list: list[ApprovalResponse] = Field(alias="approvalList")
    total: int


class ApprovalTaskResponse(BaseModel):
    id: int
    instance_id: int = Field(alias="instanceId")
    node_name: str = Field(alias="nodeName")
    approver_id: int = Field(alias="approverId")
    status: str
    handled_at: datetime | None = Field(alias="handledAt")


class ApprovalRecordResponse(BaseModel):
    id: int
    instance_id: int = Field(alias="instanceId")
    task_id: int | None = Field(alias="taskId")
    operator_id: int = Field(alias="operatorId")
    action: str
    comment: str | None
    operated_at: datetime = Field(alias="operatedAt")


class ApprovalDetailResponse(BaseModel):
    approval: ApprovalResponse
    tasks: list[ApprovalTaskResponse]
    records: list[ApprovalRecordResponse]


class ApprovalActionRequest(BaseModel):
    comment: str | None = None


class ApprovalTransferRequest(BaseModel):
    target_employee_id: int = Field(alias="targetEmployeeId")
    comment: str | None = None
