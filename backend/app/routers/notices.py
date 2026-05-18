# 公告路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/notice_service.py。
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.notice import NoticeCreate, NoticeDetailResponse, NoticeListResponse, NoticeResponse, NoticeUpdate
from app.services.notice_service import create_notice, delete_notice, get_notice_detail, get_notices, read_notice, update_notice

router = APIRouter(prefix="/api/notices", tags=["公告"])


@router.get("", response_model=NoticeListResponse)
def list_notices_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    notice_type: str | None = Query(default=None, alias="noticeType"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NoticeListResponse:
    return get_notices(db, keyword, status_value, notice_type, page, page_size, current_user)


@router.get("/{notice_id}", response_model=NoticeDetailResponse)
def notice_detail_api(
    notice_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NoticeDetailResponse:
    return get_notice_detail(db, notice_id, current_user)


@router.post("", response_model=NoticeResponse)
def create_notice_api(
    payload: NoticeCreate,
    current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> NoticeResponse:
    return create_notice(db, payload, current_user.employee_id)


@router.put("/{notice_id}", response_model=NoticeResponse)
def update_notice_api(
    notice_id: int,
    payload: NoticeUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> NoticeResponse:
    return update_notice(db, notice_id, payload)


@router.delete("/{notice_id}", response_model=SuccessResponse)
def delete_notice_api(
    notice_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_notice(db, notice_id)
    return SuccessResponse()


@router.post("/{notice_id}/read", response_model=SuccessResponse)
def read_notice_api(
    notice_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    read_notice(db, notice_id, current_user)
    return SuccessResponse()
