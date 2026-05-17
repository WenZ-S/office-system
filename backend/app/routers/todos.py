# 待办路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/dashboard_service.py。
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.dashboard import TodoListResponse
from app.services.dashboard_service import get_todos, mark_todo_done

router = APIRouter(prefix="/api/todos", tags=["待办"])


@router.get("", response_model=TodoListResponse)
def list_todos_api(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    status_value: str | None = Query(default=None, alias="status"),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TodoListResponse:
    return get_todos(db, current_user.employee_id, page, page_size, status_value)


@router.put("/{todo_id}/done", response_model=SuccessResponse)
def done_todo_api(
    todo_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    if not mark_todo_done(db, todo_id, current_user.employee_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="待办不存在")
    return SuccessResponse()
