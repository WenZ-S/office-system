# Office Backend

## 运行

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

接口地址默认：

```text
http://127.0.0.1:8000
```

初始化数据库：

```bash
mysql -uroot -p123456 < ..\docs\office_init.sql
```
