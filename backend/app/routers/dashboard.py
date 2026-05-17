# 工作台路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/dashboard_service.py。
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.models.entities import SysUser
from app.schemas.dashboard import DashboardOverviewResponse
from app.services.dashboard_service import get_dashboard_overview

router = APIRouter(prefix="/api/dashboard", tags=["工作台"])


@router.get("/overview", response_model=DashboardOverviewResponse)
def overview_api(
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardOverviewResponse:
    return get_dashboard_overview(db, current_user.employee_id)
