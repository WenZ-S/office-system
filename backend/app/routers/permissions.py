# 权限路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/permission_service.py。
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.permission import (
    MenuTreeResponse,
    RoleCreate,
    RoleListResponse,
    RoleMenuAssign,
    RoleResponse,
    RoleUpdate,
    UnboundEmployeeListResponse,
    UserCreate,
    UserListResponse,
    UserPasswordReset,
    UserResponse,
    UserRoleAssign,
    UserUpdate,
)
from app.services.permission_service import (
    assign_role_menus,
    assign_user_roles,
    create_role,
    create_user,
    delete_role,
    get_menu_tree,
    get_roles,
    get_unbound_employees,
    get_users,
    reset_user_password,
    update_role,
    update_user,
)

router = APIRouter(tags=["权限"])


@router.get("/api/users", response_model=UserListResponse)
def list_users_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> UserListResponse:
    return get_users(db, keyword, status_value, page, page_size)


@router.get("/api/users/unbound-employees", response_model=UnboundEmployeeListResponse)
def list_unbound_employees_api(
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=100, alias="pageSize", ge=1, le=200),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> UnboundEmployeeListResponse:
    # response_model 会把服务层返回的 Pydantic 对象序列化为前端需要的 JSON。
    # 这里仍然加 ADMIN 权限，因为“查看哪些员工未开通账号”属于权限管理能力。
    return get_unbound_employees(db, keyword, page, page_size)


@router.post("/api/users", response_model=UserResponse)
def create_user_api(
    payload: UserCreate,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> UserResponse:
    return create_user(db, payload)


@router.put("/api/users/{user_id:int}", response_model=UserResponse)
def update_user_api(
    user_id: int,
    payload: UserUpdate,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> UserResponse:
    return update_user(db, user_id, payload)


@router.put("/api/users/{user_id:int}/password", response_model=SuccessResponse)
def reset_password_api(
    user_id: int,
    payload: UserPasswordReset,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    reset_user_password(db, user_id, payload.password)
    return SuccessResponse()


@router.put("/api/users/{user_id:int}/roles", response_model=SuccessResponse)
def assign_user_roles_api(
    user_id: int,
    payload: UserRoleAssign,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    assign_user_roles(db, user_id, payload.role_ids)
    return SuccessResponse()


@router.get("/api/roles", response_model=RoleListResponse)
def list_roles_api(
    keyword: str | None = None,
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> RoleListResponse:
    return get_roles(db, keyword, status_value, page, page_size)


@router.post("/api/roles", response_model=RoleResponse)
def create_role_api(
    payload: RoleCreate,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> RoleResponse:
    return create_role(db, payload)


@router.put("/api/roles/{role_id:int}", response_model=RoleResponse)
def update_role_api(
    role_id: int,
    payload: RoleUpdate,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> RoleResponse:
    return update_role(db, role_id, payload)


@router.delete("/api/roles/{role_id:int}", response_model=SuccessResponse)
def delete_role_api(
    role_id: int,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_role(db, role_id)
    return SuccessResponse()


@router.get("/api/menus/tree", response_model=MenuTreeResponse)
def menu_tree_api(
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> MenuTreeResponse:
    return get_menu_tree(db)


@router.put("/api/roles/{role_id:int}/menus", response_model=SuccessResponse)
def assign_role_menus_api(
    role_id: int,
    payload: RoleMenuAssign,
    _: SysUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    assign_role_menus(db, role_id, payload.menu_ids)
    return SuccessResponse()
