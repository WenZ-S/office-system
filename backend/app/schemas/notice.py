# 公告数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from datetime import datetime

from pydantic import BaseModel, Field


class NoticeScopePayload(BaseModel):
    scope_type: str = Field(alias="scopeType")
    scope_id: int | None = Field(default=None, alias="scopeId")


class NoticeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    notice_type: str = Field(alias="noticeType", min_length=1, max_length=50)
    content: str
    scope: list[NoticeScopePayload] = []
    publish_at: datetime | None = Field(default=None, alias="publishAt")
    status: str = "DRAFT"


class NoticeUpdate(NoticeCreate):
    pass


class NoticeScopeResponse(BaseModel):
    id: int
    notice_id: int = Field(alias="noticeId")
    scope_type: str = Field(alias="scopeType")
    scope_id: int | None = Field(alias="scopeId")


class NoticeResponse(BaseModel):
    id: int
    title: str
    notice_type: str = Field(alias="noticeType")
    content: str
    status: str
    publish_at: datetime | None = Field(alias="publishAt")
    created_by: int = Field(alias="createdBy")


class NoticeDetailResponse(BaseModel):
    notice: NoticeResponse
    scope: list[NoticeScopeResponse]


class NoticeListResponse(BaseModel):
    notice_list: list[NoticeResponse] = Field(alias="noticeList")
    total: int
