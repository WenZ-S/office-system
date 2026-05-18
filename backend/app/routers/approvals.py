# 审批路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/approval_service.py。
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.approval import (
    ApprovalActionRequest,
    ApprovalDetailResponse,
    ApprovalListResponse,
    ApprovalResponse,
    ApprovalSubmit,
    ApprovalTransferRequest,
    ApprovalTypeCreate,
    ApprovalTypeListResponse,
    ApprovalTypeResponse,
    ApprovalTypeUpdate,
)
from app.schemas.common import SuccessResponse
from app.services.approval_service import (
    approve_approval,
    create_approval_type,
    delete_approval_type,
    get_approval_detail,
    get_approval_todos,
    get_approval_types,
    get_approvals,
    reject_approval,
    submit_approval,
    transfer_approval,
    update_approval_type,
    withdraw_approval,
)

router = APIRouter(tags=["审批"])


@router.get("/api/approval/types", response_model=ApprovalTypeListResponse)
def list_approval_types_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalTypeListResponse:
    return get_approval_types(db, keyword, status_value, page, page_size)


@router.post("/api/approval/types", response_model=ApprovalTypeResponse)
def create_approval_type_api(
    payload: ApprovalTypeCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> ApprovalTypeResponse:
    return create_approval_type(db, payload)


@router.put("/api/approval/types/{type_id}", response_model=ApprovalTypeResponse)
def update_approval_type_api(
    type_id: int,
    payload: ApprovalTypeUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> ApprovalTypeResponse:
    return update_approval_type(db, type_id, payload)


@router.delete("/api/approval/types/{type_id}", response_model=SuccessResponse)
def delete_approval_type_api(
    type_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_approval_type(db, type_id)
    return SuccessResponse()


@router.post("/api/approvals", response_model=ApprovalResponse)
def submit_approval_api(
    payload: ApprovalSubmit,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalResponse:
    return submit_approval(db, payload, current_user.employee_id)


@router.get("/api/approvals", response_model=ApprovalListResponse)
def list_approvals_api(
    type_id: int | None = Query(default=None, alias="typeId"),
    status_value: str | None = Query(default=None, alias="status"),
    applicant_id: int | None = Query(default=None, alias="applicantId"),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN", "FINANCE")),
    db: Session = Depends(get_db),
) -> ApprovalListResponse:
    return get_approvals(db, type_id, status_value, applicant_id, start_date, end_date, page, page_size)


@router.get("/api/approvals/my", response_model=ApprovalListResponse)
def my_approvals_api(
    type_id: int | None = Query(default=None, alias="typeId"),
    status_value: str | None = Query(default=None, alias="status"),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalListResponse:
    return get_approvals(db, type_id, status_value, current_user.employee_id, start_date, end_date, page, page_size)


@router.get("/api/approvals/todo", response_model=ApprovalListResponse)
def todo_approvals_api(
    type_id: int | None = Query(default=None, alias="typeId"),
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalListResponse:
    return get_approval_todos(db, current_user.employee_id, type_id, status_value, page, page_size)


@router.get("/api/approvals/{approval_id}", response_model=ApprovalDetailResponse)
def approval_detail_api(
    approval_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalDetailResponse:
    return get_approval_detail(db, approval_id, current_user)


@router.post("/api/approvals/{approval_id}/approve", response_model=SuccessResponse)
def approve_approval_api(
    approval_id: int,
    payload: ApprovalActionRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    approve_approval(db, approval_id, current_user.employee_id, payload.comment)
    return SuccessResponse()


@router.post("/api/approvals/{approval_id}/reject", response_model=SuccessResponse)
def reject_approval_api(
    approval_id: int,
    payload: ApprovalActionRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    reject_approval(db, approval_id, current_user.employee_id, payload.comment)
    return SuccessResponse()


@router.post("/api/approvals/{approval_id}/withdraw", response_model=SuccessResponse)
def withdraw_approval_api(
    approval_id: int,
    payload: ApprovalActionRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    withdraw_approval(db, approval_id, current_user.employee_id, payload.comment)
    return SuccessResponse()


@router.post("/api/approvals/{approval_id}/transfer", response_model=SuccessResponse)
def transfer_approval_api(
    approval_id: int,
    payload: ApprovalTransferRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    transfer_approval(db, approval_id, current_user.employee_id, payload.target_employee_id, payload.comment)
    return SuccessResponse()
