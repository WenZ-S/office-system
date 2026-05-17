# 权限服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.entities import OrgEmployee, SysMenu, SysRole, SysRoleMenu, SysUser, SysUserRole
from app.schemas.permission import (
    MenuTreeNode,
    MenuTreeResponse,
    RoleCreate,
    RoleListResponse,
    RoleResponse,
    RoleUpdate,
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)


def _user_response(user: SysUser) -> UserResponse:
    return UserResponse(id=user.id, employeeId=user.employee_id, username=user.username, status=user.status)


def _role_response(role: SysRole) -> RoleResponse:
    return RoleResponse(
        id=role.id,
        roleName=role.role_name,
        roleCode=role.role_code,
        dataScope=role.data_scope,
        status=role.status,
    )


def get_users(
    db: Session,
    keyword: str | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> UserListResponse:
    conditions = [SysUser.deleted == 0]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(or_(SysUser.username.like(like_value), SysUser.employee_id == _safe_int(keyword)))
    if status_value:
        conditions.append(SysUser.status == status_value)

    total = db.scalar(select(func.count()).select_from(SysUser).where(*conditions)) or 0
    rows = db.scalars(
        select(SysUser)
        .where(*conditions)
        .order_by(SysUser.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return UserListResponse(userList=[_user_response(row) for row in rows], total=total)


def _safe_int(value: str) -> int:
    try:
        return int(value)
    except ValueError:
        return -1


def create_user(db: Session, payload: UserCreate) -> UserResponse:
    employee_exists = db.scalar(
        select(OrgEmployee.id).where(
            OrgEmployee.id == payload.employee_id,
            OrgEmployee.deleted == 0,
        )
    )
    if not employee_exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="员工不存在")

    exists = db.scalar(
        select(SysUser.id).where(
            or_(SysUser.username == payload.username, SysUser.employee_id == payload.employee_id),
            SysUser.deleted == 0,
        )
    )
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="账号或员工已绑定用户")

    user = SysUser(
        employee_id=payload.employee_id,
        username=payload.username,
        password_hash=hash_password(payload.password),
        status=payload.status,
        deleted=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_response(user)


def update_user(db: Session, user_id: int, payload: UserUpdate) -> UserResponse:
    user = db.get(SysUser, user_id)
    if not user or user.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    exists = db.scalar(
        select(SysUser.id).where(
            SysUser.username == payload.username,
            SysUser.id != user_id,
            SysUser.deleted == 0,
        )
    )
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="账号已存在")

    user.username = payload.username
    user.status = payload.status
    db.commit()
    db.refresh(user)
    return _user_response(user)


def reset_user_password(db: Session, user_id: int, password: str) -> None:
    user = db.get(SysUser, user_id)
    if not user or user.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    user.password_hash = hash_password(password)
    db.commit()


def assign_user_roles(db: Session, user_id: int, role_ids: list[int]) -> None:
    user = db.get(SysUser, user_id)
    if not user or user.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    db.query(SysUserRole).filter(SysUserRole.user_id == user_id).delete()
    for role_id in sorted(set(role_ids)):
        db.add(SysUserRole(user_id=user_id, role_id=role_id))
    db.commit()


def get_roles(
    db: Session,
    keyword: str | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> RoleListResponse:
    conditions = [SysRole.deleted == 0]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(or_(SysRole.role_name.like(like_value), SysRole.role_code.like(like_value)))
    if status_value:
        conditions.append(SysRole.status == status_value)

    total = db.scalar(select(func.count()).select_from(SysRole).where(*conditions)) or 0
    rows = db.scalars(
        select(SysRole)
        .where(*conditions)
        .order_by(SysRole.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return RoleListResponse(roleList=[_role_response(row) for row in rows], total=total)


def create_role(db: Session, payload: RoleCreate) -> RoleResponse:
    exists = db.scalar(select(SysRole.id).where(SysRole.role_code == payload.role_code, SysRole.deleted == 0))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="角色编码已存在")

    role = SysRole(
        role_name=payload.role_name,
        role_code=payload.role_code,
        data_scope=payload.data_scope,
        status=payload.status,
        deleted=0,
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return _role_response(role)


def update_role(db: Session, role_id: int, payload: RoleUpdate) -> RoleResponse:
    role = db.get(SysRole, role_id)
    if not role or role.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在")

    role.role_name = payload.role_name
    role.data_scope = payload.data_scope
    role.status = payload.status
    db.commit()
    db.refresh(role)
    return _role_response(role)


def delete_role(db: Session, role_id: int) -> None:
    role = db.get(SysRole, role_id)
    if not role or role.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在")

    bound_count = db.scalar(select(func.count()).select_from(SysUserRole).where(SysUserRole.role_id == role_id)) or 0
    if bound_count:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="角色已绑定用户，不能删除")

    role.deleted = 1
    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
    db.commit()


def get_menu_tree(db: Session) -> MenuTreeResponse:
    menus = db.scalars(select(SysMenu).order_by(SysMenu.parent_id, SysMenu.id)).all()
    node_map = {
        menu.id: MenuTreeNode(
            id=menu.id,
            parentId=menu.parent_id,
            menuName=menu.menu_name,
            menuCode=menu.menu_code,
            menuType=menu.menu_type,
            path=menu.path,
            component=menu.component,
            children=[],
        )
        for menu in menus
    }

    roots: list[MenuTreeNode] = []
    for menu in menus:
        node = node_map[menu.id]
        parent = node_map.get(menu.parent_id)
        if parent:
            parent.children.append(node)
        else:
            roots.append(node)
    return MenuTreeResponse(menuTree=roots)


def assign_role_menus(db: Session, role_id: int, menu_ids: list[int]) -> None:
    role = db.get(SysRole, role_id)
    if not role or role.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在")

    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
    for menu_id in sorted(set(menu_ids)):
        db.add(SysRoleMenu(role_id=role_id, menu_id=menu_id))
    db.commit()
