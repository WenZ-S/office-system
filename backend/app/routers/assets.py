# 资产路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/asset_service.py。
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.asset import (
    AssetActionRequest,
    AssetCheckCreate,
    AssetCheckDetailsSubmit,
    AssetCheckListResponse,
    AssetCheckResponse,
    AssetCreate,
    AssetDetailResponse,
    AssetListResponse,
    AssetResponse,
    AssetUpdate,
)
from app.schemas.common import SuccessResponse
from app.services.asset_service import create_asset, create_check, get_asset_detail, get_assets, get_checks, get_my_assets, operate_asset, submit_check_details, update_asset

router = APIRouter(prefix="/api/assets", tags=["资产"])


@router.get("", response_model=AssetListResponse)
def list_assets_api(
    keyword: str | None = None,
    asset_type: str | None = Query(default=None, alias="assetType"),
    status_value: str | None = Query(default=None, alias="status"),
    dept_id: int | None = Query(default=None, alias="deptId"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AssetListResponse:
    return get_assets(db, keyword, asset_type, status_value, dept_id, page, page_size)


@router.get("/my", response_model=AssetListResponse)
def my_assets_api(
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssetListResponse:
    return get_my_assets(db, current_user.employee_id, status_value, page, page_size)


@router.post("", response_model=AssetResponse)
def create_asset_api(payload: AssetCreate, _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> AssetResponse:
    return create_asset(db, payload)


@router.put("/{asset_id:int}", response_model=AssetResponse)
def update_asset_api(asset_id: int, payload: AssetUpdate, _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> AssetResponse:
    return update_asset(db, asset_id, payload)


@router.post("/{asset_id:int}/assign", response_model=SuccessResponse)
def assign_asset_api(asset_id: int, payload: AssetActionRequest, current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> SuccessResponse:
    operate_asset(db, asset_id, "ALLOCATE", current_user.employee_id, payload.employee_id, payload.dept_id)
    return SuccessResponse()


@router.post("/{asset_id:int}/return", response_model=SuccessResponse)
def return_asset_api(asset_id: int, payload: AssetActionRequest, current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> SuccessResponse:
    operate_asset(db, asset_id, "RETURN", current_user.employee_id)
    return SuccessResponse()


@router.post("/{asset_id:int}/repair", response_model=SuccessResponse)
def repair_asset_api(asset_id: int, payload: AssetActionRequest, current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> SuccessResponse:
    operate_asset(db, asset_id, "REPAIR", current_user.employee_id, payload.employee_id, payload.dept_id)
    return SuccessResponse()


@router.post("/{asset_id:int}/scrap", response_model=SuccessResponse)
def scrap_asset_api(asset_id: int, payload: AssetActionRequest, current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> SuccessResponse:
    operate_asset(db, asset_id, "SCRAP", current_user.employee_id, payload.employee_id, payload.dept_id)
    return SuccessResponse()


@router.get("/checks", response_model=AssetCheckListResponse)
def list_checks_api(
    dept_id: int | None = Query(default=None, alias="deptId"),
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> AssetCheckListResponse:
    return get_checks(db, dept_id, status_value, page, page_size)


@router.post("/checks", response_model=AssetCheckResponse)
def create_check_api(payload: AssetCheckCreate, _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> AssetCheckResponse:
    return create_check(db, payload)


@router.post("/checks/{check_id}/details", response_model=SuccessResponse)
def submit_check_details_api(check_id: int, payload: AssetCheckDetailsSubmit, current_user: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> SuccessResponse:
    submit_check_details(db, check_id, payload.details, current_user.employee_id)
    return SuccessResponse()


@router.get("/{asset_id:int}", response_model=AssetDetailResponse)
def asset_detail_api(asset_id: int, _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")), db: Session = Depends(get_db)) -> AssetDetailResponse:
    return get_asset_detail(db, asset_id)
