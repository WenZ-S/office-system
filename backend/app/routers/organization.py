# 组织架构路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/organization_service.py。
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.organization import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentTreeResponse,
    DepartmentUpdate,
    PositionCreate,
    PositionListResponse,
    PositionResponse,
    PositionUpdate,
)
from app.services.organization_service import (
    create_department,
    create_position,
    delete_department,
    delete_position,
    get_department_tree,
    get_positions,
    update_department,
    update_position,
)

router = APIRouter(tags=["组织"])


@router.get("/api/departments/tree", response_model=DepartmentTreeResponse)
def department_tree_api(
    status_value: str | None = Query(default=None, alias="status"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> DepartmentTreeResponse:
    return get_department_tree(db, status_value)


@router.post("/api/departments", response_model=DepartmentResponse)
def create_department_api(
    payload: DepartmentCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> DepartmentResponse:
    return create_department(db, payload)


@router.put("/api/departments/{dept_id}", response_model=DepartmentResponse)
def update_department_api(
    dept_id: int,
    payload: DepartmentUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> DepartmentResponse:
    return update_department(db, dept_id, payload)


@router.delete("/api/departments/{dept_id}", response_model=SuccessResponse)
def delete_department_api(
    dept_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_department(db, dept_id)
    return SuccessResponse()


@router.get("/api/positions", response_model=PositionListResponse)
def position_list_api(
    dept_id: int | None = Query(default=None, alias="deptId"),
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> PositionListResponse:
    return get_positions(db, dept_id, status_value, page, page_size)


@router.post("/api/positions", response_model=PositionResponse)
def create_position_api(
    payload: PositionCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> PositionResponse:
    return create_position(db, payload)


@router.put("/api/positions/{position_id}", response_model=PositionResponse)
def update_position_api(
    position_id: int,
    payload: PositionUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> PositionResponse:
    return update_position(db, position_id, payload)


@router.delete("/api/positions/{position_id}", response_model=SuccessResponse)
def delete_position_api(
    position_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_position(db, position_id)
    return SuccessResponse()
