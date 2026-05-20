# office-system

办公管理系统，包含 Vue3 前端、FastAPI 后端、MySQL 初始化脚本和配套需求文档。

## 技术栈

- 前端：Vue3 + Vite
- 后端：Python + FastAPI + SQLAlchemy
- 数据库：MySQL

## 功能模块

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

```text
backend   FastAPI 后端项目
frontend  Vue3 前端项目
docs      需求文档、数据库设计、接口设计和初始化 SQL
```

## 本地运行

### 1. 初始化数据库

先创建 MySQL 数据库并导入初始化脚本：

```bash
mysql -uroot -p123456 < docs/office_init.sql
```

PowerShell 下也可以使用：

```bash
cmd /c "mysql -uroot -p123456 < docs\office_init.sql"
```

### 2. 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

后端地址：

```text
http://127.0.0.1:8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端地址：

```text
http://127.0.0.1:5173
```

## 默认测试账号

```text
admin / 123456
hr / 123456
finance / 123456
dev / 123456
```

这些账号和默认数据库密码仅用于本地开发演示，生产环境请修改数据库账号、用户密码和 `SECRET_KEY`。

## 文档

项目文档位于 `docs` 目录：

- `办公管理系统需求文档.md`
- `办公管理系统数据库设计.md`
- `办公管理系统接口设计.csv`
- `office_init.sql`

## License

MIT
