# 项目后端入口：先看这里了解 FastAPI 如何注册中间件和各业务路由，再进入 routers/services 追业务流程。
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import approvals, assets, attendance, auth, dashboard, employees, files, meetings, notices, organization, permissions, reports, system, todos


app = FastAPI(title="办公管理系统 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(todos.router)
app.include_router(organization.router)
app.include_router(employees.router)
app.include_router(permissions.router)
app.include_router(approvals.router)
app.include_router(attendance.router)
app.include_router(notices.router)
app.include_router(meetings.router)
app.include_router(files.router)
app.include_router(assets.router)
app.include_router(reports.router)
app.include_router(system.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
