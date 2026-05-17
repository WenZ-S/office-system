# 员工路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/employee_service.py。
from fastapi import APIRouter, Depends, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeDetailResponse,
    EmployeeImportResponse,
    EmployeeListResponse,
    EmployeeResponse,
    EmployeeResignRequest,
    EmployeeUpdate,
)
from app.services.employee_service import (
    create_employee,
    export_employees,
    get_employee_detail,
    get_employees,
    import_employees,
    resign_employee,
    update_employee,
)

router = APIRouter(prefix="/api/employees", tags=["员工"])


@router.get("", response_model=EmployeeListResponse)
def list_employees_api(
    keyword: str | None = None,
    dept_id: int | None = Query(default=None, alias="deptId"),
    status_value: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeListResponse:
    return get_employees(db, keyword, dept_id, status_value, page, page_size)


@router.get("/export")
def export_employees_api(
    keyword: str | None = None,
    dept_id: int | None = Query(default=None, alias="deptId"),
    status_value: str | None = Query(default=None, alias="status"),
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> Response:
    content = export_employees(db, keyword, dept_id, status_value)
    return Response(
        content="\ufeff" + content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=employees.csv"},
    )


@router.get("/{employee_id}", response_model=EmployeeDetailResponse)
def employee_detail_api(
    employee_id: int,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeDetailResponse:
    return EmployeeDetailResponse(employee=get_employee_detail(db, employee_id))


@router.post("", response_model=EmployeeResponse)
def create_employee_api(
    payload: EmployeeCreate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeResponse:
    return create_employee(db, payload)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee_api(
    employee_id: int,
    payload: EmployeeUpdate,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeResponse:
    return update_employee(db, employee_id, payload)


@router.put("/{employee_id}/resign", response_model=SuccessResponse)
def resign_employee_api(
    employee_id: int,
    payload: EmployeeResignRequest,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    resign_employee(db, employee_id, payload.leave_date)
    return SuccessResponse()


@router.post("/import", response_model=EmployeeImportResponse)
async def import_employees_api(
    file: UploadFile,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> EmployeeImportResponse:
    return await import_employees(db, file)
