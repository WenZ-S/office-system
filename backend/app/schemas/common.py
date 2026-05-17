# 通用数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from pydantic import BaseModel


class SuccessResponse(BaseModel):
    success: bool = True
