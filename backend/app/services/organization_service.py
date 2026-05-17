# 组织架构服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import OrgDepartment, OrgEmployee, OrgPosition
from app.schemas.organization import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentTreeNode,
    DepartmentTreeResponse,
    DepartmentUpdate,
    PositionCreate,
    PositionListResponse,
    PositionResponse,
    PositionUpdate,
)


def _department_response(dept: OrgDepartment) -> DepartmentResponse:
    return DepartmentResponse(
        id=dept.id,
        parentId=dept.parent_id,
        deptName=dept.dept_name,
        deptCode=dept.dept_code,
        leaderId=dept.leader_id,
        status=dept.status,
    )


def _position_response(position: OrgPosition) -> PositionResponse:
    return PositionResponse(
        id=position.id,
        deptId=position.dept_id,
        positionName=position.position_name,
        positionCode=position.position_code,
        status=position.status,
    )


def get_department_tree(db: Session, status_value: str | None) -> DepartmentTreeResponse:
    conditions = [OrgDepartment.deleted == 0]
    if status_value:
        conditions.append(OrgDepartment.status == status_value)

    departments = db.scalars(
        select(OrgDepartment).where(*conditions).order_by(OrgDepartment.parent_id, OrgDepartment.id)
    ).all()

    node_map = {
        dept.id: DepartmentTreeNode(
            id=dept.id,
            parentId=dept.parent_id,
            deptName=dept.dept_name,
            deptCode=dept.dept_code,
            leaderId=dept.leader_id,
            status=dept.status,
            children=[],
        )
        for dept in departments
    }

    roots: list[DepartmentTreeNode] = []
    for dept in departments:
        node = node_map[dept.id]
        parent = node_map.get(dept.parent_id)
        if parent:
            parent.children.append(node)
        else:
            roots.append(node)

    return DepartmentTreeResponse(departmentTree=roots)


def _check_department_code(db: Session, dept_code: str, exclude_id: int | None = None) -> None:
    conditions = [OrgDepartment.dept_code == dept_code, OrgDepartment.deleted == 0]
    if exclude_id is not None:
        conditions.append(OrgDepartment.id != exclude_id)
    exists = db.scalar(select(OrgDepartment.id).where(*conditions))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="部门编码已存在")


def create_department(db: Session, payload: DepartmentCreate) -> DepartmentResponse:
    _check_department_code(db, payload.dept_code)
    department = OrgDepartment(
        parent_id=payload.parent_id,
        dept_name=payload.dept_name,
        dept_code=payload.dept_code,
        leader_id=payload.leader_id,
        status=payload.status,
        deleted=0,
    )
    db.add(department)
    db.commit()
    db.refresh(department)
    return _department_response(department)


def update_department(db: Session, dept_id: int, payload: DepartmentUpdate) -> DepartmentResponse:
    department = db.get(OrgDepartment, dept_id)
    if not department or department.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="部门不存在")
    if payload.parent_id == dept_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="上级部门不能是自己")

    _check_department_code(db, payload.dept_code, exclude_id=dept_id)
    department.parent_id = payload.parent_id
    department.dept_name = payload.dept_name
    department.dept_code = payload.dept_code
    department.leader_id = payload.leader_id
    department.status = payload.status
    db.commit()
    db.refresh(department)
    return _department_response(department)


def delete_department(db: Session, dept_id: int) -> None:
    department = db.get(OrgDepartment, dept_id)
    if not department or department.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="部门不存在")

    child_count = db.scalar(
        select(func.count()).select_from(OrgDepartment).where(
            OrgDepartment.parent_id == dept_id,
            OrgDepartment.deleted == 0,
        )
    )
    employee_count = db.scalar(
        select(func.count()).select_from(OrgEmployee).where(
            OrgEmployee.dept_id == dept_id,
            OrgEmployee.deleted == 0,
        )
    )
    if child_count or employee_count:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="部门下存在子部门或员工，不能删除")

    department.deleted = 1
    db.commit()


def get_positions(
    db: Session,
    dept_id: int | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> PositionListResponse:
    conditions = [OrgPosition.deleted == 0]
    if dept_id:
        conditions.append(OrgPosition.dept_id == dept_id)
    if status_value:
        conditions.append(OrgPosition.status == status_value)

    total = db.scalar(select(func.count()).select_from(OrgPosition).where(*conditions)) or 0
    rows = db.scalars(
        select(OrgPosition)
        .where(*conditions)
        .order_by(OrgPosition.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return PositionListResponse(
        positionList=[_position_response(row) for row in rows],
        total=total,
    )


def _check_position_code(db: Session, position_code: str, exclude_id: int | None = None) -> None:
    conditions = [OrgPosition.position_code == position_code, OrgPosition.deleted == 0]
    if exclude_id is not None:
        conditions.append(OrgPosition.id != exclude_id)
    exists = db.scalar(select(OrgPosition.id).where(*conditions))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="岗位编码已存在")


def _ensure_department_exists(db: Session, dept_id: int) -> None:
    exists = db.scalar(
        select(OrgDepartment.id).where(
            OrgDepartment.id == dept_id,
            OrgDepartment.deleted == 0,
            OrgDepartment.status == "ACTIVE",
        )
    )
    if not exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="所属部门不存在或已停用")


def create_position(db: Session, payload: PositionCreate) -> PositionResponse:
    _ensure_department_exists(db, payload.dept_id)
    _check_position_code(db, payload.position_code)
    position = OrgPosition(
        dept_id=payload.dept_id,
        position_name=payload.position_name,
        position_code=payload.position_code,
        status=payload.status,
        deleted=0,
    )
    db.add(position)
    db.commit()
    db.refresh(position)
    return _position_response(position)


def update_position(db: Session, position_id: int, payload: PositionUpdate) -> PositionResponse:
    position = db.get(OrgPosition, position_id)
    if not position or position.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="岗位不存在")

    _ensure_department_exists(db, payload.dept_id)
    _check_position_code(db, payload.position_code, exclude_id=position_id)
    position.dept_id = payload.dept_id
    position.position_name = payload.position_name
    position.position_code = payload.position_code
    position.status = payload.status
    db.commit()
    db.refresh(position)
    return _position_response(position)


def delete_position(db: Session, position_id: int) -> None:
    position = db.get(OrgPosition, position_id)
    if not position or position.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="岗位不存在")

    employee_count = db.scalar(
        select(func.count()).select_from(OrgEmployee).where(
            OrgEmployee.position_id == position_id,
            OrgEmployee.deleted == 0,
        )
    )
    if employee_count:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="岗位下存在员工，不能删除")

    position.deleted = 1
    db.commit()
