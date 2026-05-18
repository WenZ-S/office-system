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
    UnboundEmployeeListResponse,
    UnboundEmployeeResponse,
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)


def _user_response(user: SysUser) -> UserResponse:
    return UserResponse(id=user.id, employeeId=user.employee_id, username=user.username, status=user.status)


def _user_response_with_roles(db: Session, user: SysUser) -> UserResponse:
    # 用户列表页需要展示和编辑角色授权，因此这里补充当前用户已绑定的角色 ID。
    # 角色名称、编码仍由角色列表接口提供，前端用 roleIds 和 sysRoles 做匹配展示。
    role_ids = list(db.scalars(select(SysUserRole.role_id).where(SysUserRole.user_id == user.id)).all())
    return UserResponse(
        id=user.id,
        employeeId=user.employee_id,
        username=user.username,
        status=user.status,
        roleIds=role_ids,
    )


def _unbound_employee_response(employee: OrgEmployee) -> UnboundEmployeeResponse:
    return UnboundEmployeeResponse(
        id=employee.id,
        employeeNo=employee.employee_no,
        realName=employee.real_name,
        deptId=employee.dept_id,
        positionId=employee.position_id,
    )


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
    return UserListResponse(userList=[_user_response_with_roles(db, row) for row in rows], total=total)


def _safe_int(value: str) -> int:
    try:
        return int(value)
    except ValueError:
        return -1


def _hash_user_password(password: str) -> str:
    try:
        return hash_password(password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


def get_unbound_employees(db: Session, keyword: str | None, page: int, page_size: int) -> UnboundEmployeeListResponse:
    # 业务含义：查询“还没有登录账号”的在职员工，用于管理员开通账号时选择员工。
    # FastAPI 路由层只负责接收 page/pageSize/keyword，真正的过滤规则放在服务层，方便复用和测试。
    bound_employee_ids = select(SysUser.employee_id).where(SysUser.deleted == 0)
    conditions = [
        OrgEmployee.deleted == 0,
        OrgEmployee.employee_status == "ACTIVE",
        OrgEmployee.id.not_in(bound_employee_ids),
    ]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(or_(OrgEmployee.real_name.like(like_value), OrgEmployee.employee_no.like(like_value)))

    total = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions)) or 0
    rows = db.scalars(
        select(OrgEmployee)
        .where(*conditions)
        .order_by(OrgEmployee.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return UnboundEmployeeListResponse(employeeList=[_unbound_employee_response(row) for row in rows], total=total)


def create_user(db: Session, payload: UserCreate) -> UserResponse:
    # 创建用户时仍然坚持“一名员工只能绑定一个登录账号”。
    # 多个普通员工/财务/人事应通过多条员工档案 + 多个账号 + 相同角色来实现，而不是多个账号共用同一个 employee_id。
    employee_exists = db.scalar(
        select(OrgEmployee.id).where(
            OrgEmployee.id == payload.employee_id,
            OrgEmployee.deleted == 0,
            OrgEmployee.employee_status == "ACTIVE",
        )
    )
    if not employee_exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="员工不存在或不可用")

    # 拆开校验可以让前端显示更准确的错误：
    # 1. 用户名重复，是账号命名问题；
    # 2. 员工已绑定，是业务关系问题。
    username_exists = db.scalar(select(SysUser.id).where(SysUser.username == payload.username, SysUser.deleted == 0))
    if username_exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="账号已存在")

    employee_bound = db.scalar(
        select(SysUser.id).where(SysUser.employee_id == payload.employee_id, SysUser.deleted == 0)
    )
    if employee_bound:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该员工已绑定登录账号")

    role_ids = sorted(set(payload.role_ids))
    if role_ids:
        valid_role_ids = set(
            db.scalars(
                select(SysRole.id).where(
                    SysRole.id.in_(role_ids),
                    SysRole.deleted == 0,
                    SysRole.status == "ACTIVE",
                )
            ).all()
        )
        invalid_role_ids = [role_id for role_id in role_ids if role_id not in valid_role_ids]
        if invalid_role_ids:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="角色不存在或已停用")

    user = SysUser(
        employee_id=payload.employee_id,
        username=payload.username,
        password_hash=_hash_user_password(payload.password),
        status=payload.status,
        deleted=0,
    )
    db.add(user)
    db.flush()
    for role_id in role_ids:
        db.add(SysUserRole(user_id=user.id, role_id=role_id))
    db.commit()
    db.refresh(user)
    return _user_response_with_roles(db, user)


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
    return _user_response_with_roles(db, user)


def reset_user_password(db: Session, user_id: int, password: str) -> None:
    user = db.get(SysUser, user_id)
    if not user or user.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    user.password_hash = _hash_user_password(password)
    db.commit()


def assign_user_roles(db: Session, user_id: int, role_ids: list[int]) -> None:
    user = db.get(SysUser, user_id)
    if not user or user.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    unique_role_ids = sorted(set(role_ids))
    if unique_role_ids:
        valid_role_ids = set(
            db.scalars(
                select(SysRole.id).where(
                    SysRole.id.in_(unique_role_ids),
                    SysRole.deleted == 0,
                    SysRole.status == "ACTIVE",
                )
            ).all()
        )
        if len(valid_role_ids) != len(unique_role_ids):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="角色不存在或已停用")

    db.query(SysUserRole).filter(SysUserRole.user_id == user_id).delete()
    for role_id in unique_role_ids:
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
