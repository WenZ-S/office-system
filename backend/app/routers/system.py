# 系统管理路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/system_service.py。
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_roles
from app.models.entities import SysUser
from app.schemas.system import (
    ConfigListResponse,
    ConfigResponse,
    ConfigUpdate,
    DictItemCreate,
    DictItemListResponse,
    DictItemResponse,
    DictTypeListResponse,
    LoginLogListResponse,
    OperationLogListResponse,
)
from app.services.system_service import get_configs, get_dict_items, get_dict_types, get_login_logs, get_operation_logs, save_dict_item, update_config

router = APIRouter(tags=["系统"])


@router.get("/api/dicts/types", response_model=DictTypeListResponse)
def dict_types_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> DictTypeListResponse:
    return get_dict_types(db, keyword, status_value, page, page_size)


@router.get("/api/dicts/types/{dict_type_id}/items", response_model=DictItemListResponse)
def dict_items_api(dict_type_id: int, _: SysUser = Depends(require_roles("ADMIN")), db: Session = Depends(get_db)) -> DictItemListResponse:
    return get_dict_items(db, dict_type_id)


@router.post("/api/dicts/types/{dict_type_id}/items", response_model=DictItemResponse)
def save_dict_item_api(dict_type_id: int, payload: DictItemCreate, _: SysUser = Depends(require_roles("ADMIN")), db: Session = Depends(get_db)) -> DictItemResponse:
    return save_dict_item(db, dict_type_id, payload)


@router.get("/api/configs", response_model=ConfigListResponse)
def configs_api(keyword: str | None = None, _: SysUser = Depends(require_roles("ADMIN")), db: Session = Depends(get_db)) -> ConfigListResponse:
    return get_configs(db, keyword)


@router.put("/api/configs/{config_id}", response_model=ConfigResponse)
def update_config_api(config_id: int, payload: ConfigUpdate, _: SysUser = Depends(require_roles("ADMIN")), db: Session = Depends(get_db)) -> ConfigResponse:
    return update_config(db, config_id, payload.config_value)


@router.get("/api/logs/operations", response_model=OperationLogListResponse)
def operation_logs_api(
    module_name: str | None = Query(default=None, alias="moduleName"),
    operation_type: str | None = Query(default=None, alias="operationType"),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> OperationLogListResponse:
    return get_operation_logs(db, module_name, operation_type, start_date, end_date, page, page_size)


@router.get("/api/logs/logins", response_model=LoginLogListResponse)
def login_logs_api(
    username: str | None = None,
    login_result: str | None = Query(default=None, alias="loginResult"),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> LoginLogListResponse:
    return get_login_logs(db, username, login_result, start_date, end_date, page, page_size)
