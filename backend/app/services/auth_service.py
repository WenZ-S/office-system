# 认证服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.entities import (
    OrgEmployee,
    SysLoginLog,
    SysMenu,
    SysRole,
    SysRoleMenu,
    SysUser,
    SysUserRole,
)
from app.schemas.auth import PermissionInfo, RoleInfo, UserInfo


def write_login_log(db: Session, username: str, user_id: int | None, result: str) -> None:
    db.add(
        SysLoginLog(
            username=username,
            user_id=user_id,
            login_result=result,
            logged_at=datetime.now(),
        )
    )
    db.commit()


def get_user_by_username(db: Session, username: str) -> SysUser | None:
    stmt = select(SysUser).where(
        SysUser.username == username,
        SysUser.deleted == 0,
    )
    return db.scalar(stmt)


def get_user_by_id(db: Session, user_id: int) -> SysUser | None:
    stmt = select(SysUser).where(
        SysUser.id == user_id,
        SysUser.deleted == 0,
    )
    return db.scalar(stmt)


def build_user_info(db: Session, user: SysUser) -> UserInfo:
    employee = db.get(OrgEmployee, user.employee_id)
    if not employee or employee.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="员工不存在")

    return UserInfo(
        id=user.id,
        employeeId=user.employee_id,
        username=user.username,
        realName=employee.real_name,
        employeeNo=employee.employee_no,
        mobile=employee.mobile,
        email=employee.email,
        deptId=employee.dept_id,
        positionId=employee.position_id,
        entryDate=employee.entry_date,
        status=user.status,
    )


def get_user_roles(db: Session, user_id: int) -> list[RoleInfo]:
    stmt = (
        select(SysRole)
        .join(SysUserRole, SysUserRole.role_id == SysRole.id)
        .where(
            SysUserRole.user_id == user_id,
            SysRole.deleted == 0,
            SysRole.status == "ACTIVE",
        )
        .order_by(SysRole.id)
    )
    return [
        RoleInfo(
            id=role.id,
            roleName=role.role_name,
            roleCode=role.role_code,
            dataScope=role.data_scope,
        )
        for role in db.scalars(stmt).all()
    ]


def get_user_permissions(db: Session, user_id: int) -> list[PermissionInfo]:
    role_ids_stmt = select(SysUserRole.role_id).where(SysUserRole.user_id == user_id)
    role_ids = list(db.scalars(role_ids_stmt).all())
    if not role_ids:
        return []

    stmt = (
        select(SysMenu)
        .join(SysRoleMenu, SysRoleMenu.menu_id == SysMenu.id)
        .where(SysRoleMenu.role_id.in_(role_ids))
        .distinct()
        .order_by(SysMenu.id)
    )
    return [
        PermissionInfo(
            id=menu.id,
            parentId=menu.parent_id,
            menuName=menu.menu_name,
            menuCode=menu.menu_code,
            menuType=menu.menu_type,
            path=menu.path,
            component=menu.component,
        )
        for menu in db.scalars(stmt).all()
    ]


def login(db: Session, username: str, password: str) -> tuple[str, UserInfo]:
    user = get_user_by_username(db, username)
    if not user or user.status != "ACTIVE" or not verify_password(password, user.password_hash):
        write_login_log(db, username, user.id if user else None, "FAIL")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    write_login_log(db, username, user.id, "SUCCESS")
    return create_access_token(str(user.id)), build_user_info(db, user)


def change_password(db: Session, user: SysUser, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="旧密码错误")

    try:
        user.password_hash = hash_password(new_password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    db.commit()
