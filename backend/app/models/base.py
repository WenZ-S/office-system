# ORM 基类：所有实体统一继承 Base，新增表时先看 entities.py 的写法。
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
