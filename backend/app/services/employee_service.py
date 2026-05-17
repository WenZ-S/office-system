# 员工服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
import csv
import io
from datetime import date

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.entities import OrgDepartment, OrgEmployee, OrgPosition, SysUser
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeImportResponse,
    EmployeeListResponse,
    EmployeeResponse,
    EmployeeUpdate,
)


def _employee_response(employee: OrgEmployee) -> EmployeeResponse:
    return EmployeeResponse(
        id=employee.id,
        employeeNo=employee.employee_no,
        realName=employee.real_name,
        mobile=employee.mobile,
        email=employee.email,
        deptId=employee.dept_id,
        positionId=employee.position_id,
        entryDate=employee.entry_date,
        leaveDate=employee.leave_date,
        employeeStatus=employee.employee_status,
    )


def _ensure_department_and_position(db: Session, dept_id: int, position_id: int) -> None:
    dept_exists = db.scalar(
        select(OrgDepartment.id).where(
            OrgDepartment.id == dept_id,
            OrgDepartment.deleted == 0,
            OrgDepartment.status == "ACTIVE",
        )
    )
    if not dept_exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="部门不存在或已停用")

    position_exists = db.scalar(
        select(OrgPosition.id).where(
            OrgPosition.id == position_id,
            OrgPosition.dept_id == dept_id,
            OrgPosition.deleted == 0,
            OrgPosition.status == "ACTIVE",
        )
    )
    if not position_exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="岗位不存在或不属于该部门")


def _check_unique(
    db: Session,
    employee_no: str | None = None,
    mobile: str | None = None,
    email: str | None = None,
    exclude_id: int | None = None,
) -> None:
    conditions = [OrgEmployee.deleted == 0]
    unique_conditions = []
    if employee_no:
        unique_conditions.append(OrgEmployee.employee_no == employee_no)
    if mobile:
        unique_conditions.append(OrgEmployee.mobile == mobile)
    if email:
        unique_conditions.append(OrgEmployee.email == email)
    if not unique_conditions:
        return
    conditions.append(or_(*unique_conditions))
    if exclude_id is not None:
        conditions.append(OrgEmployee.id != exclude_id)

    exists = db.scalar(select(OrgEmployee.id).where(*conditions))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="工号、手机号或邮箱已存在")


def get_employees(
    db: Session,
    keyword: str | None,
    dept_id: int | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> EmployeeListResponse:
    conditions = [OrgEmployee.deleted == 0]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(
            or_(
                OrgEmployee.real_name.like(like_value),
                OrgEmployee.employee_no.like(like_value),
                OrgEmployee.mobile.like(like_value),
            )
        )
    if dept_id:
        conditions.append(OrgEmployee.dept_id == dept_id)
    if status_value:
        conditions.append(OrgEmployee.employee_status == status_value)

    total = db.scalar(select(func.count()).select_from(OrgEmployee).where(*conditions)) or 0
    rows = db.scalars(
        select(OrgEmployee)
        .where(*conditions)
        .order_by(OrgEmployee.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return EmployeeListResponse(
        employeeList=[_employee_response(row) for row in rows],
        total=total,
    )


def get_employee_detail(db: Session, employee_id: int) -> EmployeeResponse:
    employee = db.get(OrgEmployee, employee_id)
    if not employee or employee.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="员工不存在")
    return _employee_response(employee)


def create_employee(db: Session, payload: EmployeeCreate) -> EmployeeResponse:
    _ensure_department_and_position(db, payload.dept_id, payload.position_id)
    _check_unique(db, employee_no=payload.employee_no, mobile=payload.mobile, email=payload.email)
    employee = OrgEmployee(
        employee_no=payload.employee_no,
        real_name=payload.real_name,
        mobile=payload.mobile,
        email=payload.email,
        dept_id=payload.dept_id,
        position_id=payload.position_id,
        entry_date=payload.entry_date,
        leave_date=None,
        employee_status="ACTIVE",
        deleted=0,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return _employee_response(employee)


def update_employee(db: Session, employee_id: int, payload: EmployeeUpdate) -> EmployeeResponse:
    employee = db.get(OrgEmployee, employee_id)
    if not employee or employee.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="员工不存在")

    _ensure_department_and_position(db, payload.dept_id, payload.position_id)
    _check_unique(db, mobile=payload.mobile, email=payload.email, exclude_id=employee_id)
    employee.real_name = payload.real_name
    employee.mobile = payload.mobile
    employee.email = payload.email
    employee.dept_id = payload.dept_id
    employee.position_id = payload.position_id
    employee.employee_status = payload.status
    db.commit()
    db.refresh(employee)
    return _employee_response(employee)


def resign_employee(db: Session, employee_id: int, leave_date: date) -> None:
    employee = db.get(OrgEmployee, employee_id)
    if not employee or employee.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="员工不存在")

    employee.employee_status = "RESIGNED"
    employee.leave_date = leave_date

    user = db.scalar(select(SysUser).where(SysUser.employee_id == employee_id, SysUser.deleted == 0))
    if user:
        user.status = "DISABLED"
    db.commit()


async def import_employees(db: Session, file: UploadFile) -> EmployeeImportResponse:
    content = await file.read()
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    total = 0
    success = 0
    errors: list[str] = []

    for row in reader:
        total += 1
        try:
            payload = EmployeeCreate(
                employeeNo=row.get("employeeNo") or row.get("employee_no") or "",
                realName=row.get("realName") or row.get("real_name") or "",
                mobile=row.get("mobile") or "",
                email=row.get("email") or None,
                deptId=int(row.get("deptId") or row.get("dept_id") or 0),
                positionId=int(row.get("positionId") or row.get("position_id") or 0),
                entryDate=date.fromisoformat(row.get("entryDate") or row.get("entry_date") or ""),
            )
            create_employee(db, payload)
            success += 1
        except Exception as exc:
            db.rollback()
            errors.append(f"第{total}行：{exc}")

    return EmployeeImportResponse(total=total, success=success, failed=total - success, errors=errors)


def export_employees(
    db: Session,
    keyword: str | None,
    dept_id: int | None,
    status_value: str | None,
) -> str:
    data = get_employees(db, keyword, dept_id, status_value, page=1, page_size=10000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["employeeNo", "realName", "mobile", "email", "deptId", "positionId", "entryDate", "status"])
    for employee in data.employee_list:
        writer.writerow(
            [
                employee.employee_no,
                employee.real_name,
                employee.mobile,
                employee.email or "",
                employee.dept_id,
                employee.position_id,
                employee.entry_date.isoformat(),
                employee.employee_status,
            ]
        )
    return output.getvalue()
