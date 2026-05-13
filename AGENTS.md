# AGENTS.md

## 项目概况

当前项目是一个办公管理系统，技术栈为：

- 前端：Vue3
- 后端：Python + FastAPI
- 数据库：MySQL

当前仓库已经包含前后端代码、需求文档、数据库初始化脚本和接口设计文档。

## 已完成文档

文档都在 `docs` 目录下：

- `办公管理系统需求文档.md`：产品需求、功能模块、角色权限、业务流程。
- `办公管理系统数据库设计.md`：核心表、核心字段、表关系。
- `办公管理系统接口设计.csv`：前后端接口清单。
- `office_init.sql`：MySQL 初始化脚本，包含建表和测试数据。

## 当前功能范围

系统已完成以下模块的前后端接口和基础页面：

- 工作台
- 组织与员工管理
- 用户、角色、菜单权限
- 审批流程
- 考勤管理
- 公告通知
- 会议室管理
- 文件管理
- 办公资产管理
- 数据统计与报表
- 系统配置与日志

## 目录结构

- `backend`：FastAPI 后端项目。
- `frontend`：Vue3 + Vite 前端项目。
- `docs`：需求、数据库、接口设计和初始化 SQL。

## 后端说明

后端采用 FastAPI 分层结构：

- `backend/app/routers`：接口路由。
- `backend/app/services`：业务逻辑。
- `backend/app/schemas`：请求和响应模型。
- `backend/app/models`：SQLAlchemy 模型。
- `backend/app/db`：数据库连接。
- `backend/app/core`：配置和安全工具。

启动后端：

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

如果未安装依赖：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 前端说明

前端采用 Vue3 + Vite，当前是单页后台界面，接口通过 Vite 代理到后端：

- 前端地址：`http://127.0.0.1:5173`
- 后端地址：`http://127.0.0.1:8000`

启动前端：

```bash
cd frontend
npm install
npm run dev
```

## 数据库信息

- 数据库名：`office`
- MySQL 用户名：`root`
- MySQL 密码：`123456`
- 初始化脚本：`docs/office_init.sql`

初始化命令：

```bash
mysql -uroot -p123456 < docs/office_init.sql
```

默认测试账号：

```text
admin / 123456
```

## 后续开发约定

- 查看中文文件时使用 UTF-8，避免乱码。
- 不要破坏现有 `docs` 文档。
- 前端保持简约后台风格。
- 后端按现有 FastAPI 分层结构继续扩展。
- 核心业务规则放在后端，不依赖前端校验。
- 代码实现要考虑边界、分层和解耦。
- 本项目当前没有使用 Alembic，数据库结构以 `docs/office_init.sql` 为准。
- PowerShell 下执行 SQL 初始化可用：`cmd /c "mysql -uroot -p123456 < docs\office_init.sql"`。
