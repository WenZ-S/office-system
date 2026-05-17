# 认证路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/auth_service.py。
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.models.entities import SysUser
from app.schemas.auth import CurrentUserResponse, LoginRequest, LoginResponse, PasswordChangeRequest
from app.schemas.common import SuccessResponse
from app.services.auth_service import (
    build_user_info,
    change_password,
    get_user_permissions,
    get_user_roles,
    login,
    write_login_log,
)

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=LoginResponse)
def login_api(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    token, user_info = login(db, payload.username, payload.password)
    return LoginResponse(token=token, userInfo=user_info)


@router.post("/logout", response_model=SuccessResponse)
def logout_api(
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    write_login_log(db, current_user.username, current_user.id, "LOGOUT")
    return SuccessResponse()


@router.get("/me", response_model=CurrentUserResponse)
def me_api(
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    return CurrentUserResponse(
        userInfo=build_user_info(db, current_user),
        roles=get_user_roles(db, current_user.id),
        permissions=get_user_permissions(db, current_user.id),
    )


@router.put("/password", response_model=SuccessResponse)
def change_password_api(
    payload: PasswordChangeRequest,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    change_password(db, current_user, payload.old_password, payload.new_password)
    return SuccessResponse()
