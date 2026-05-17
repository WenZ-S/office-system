# 系统管理服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import SysConfig, SysDictItem, SysDictType, SysLoginLog, SysOperationLog
from app.schemas.system import (
    ConfigListResponse,
    ConfigResponse,
    DictItemCreate,
    DictItemListResponse,
    DictItemResponse,
    DictTypeListResponse,
    DictTypeResponse,
    LoginLogListResponse,
    LoginLogResponse,
    OperationLogListResponse,
    OperationLogResponse,
)


def _dict_type_response(row: SysDictType) -> DictTypeResponse:
    return DictTypeResponse(id=row.id, dictName=row.dict_name, dictCode=row.dict_code, status=row.status)


def _dict_item_response(row: SysDictItem) -> DictItemResponse:
    return DictItemResponse(id=row.id, dictTypeId=row.dict_type_id, itemLabel=row.item_label, itemValue=row.item_value, sortOrder=row.sort_order, status=row.status)


def get_dict_types(db: Session, keyword: str | None, status_value: str | None, page: int, page_size: int) -> DictTypeListResponse:
    conditions = [SysDictType.deleted == 0]
    if keyword:
        conditions.append(SysDictType.dict_name.like(f"%{keyword}%"))
    if status_value:
        conditions.append(SysDictType.status == status_value)
    total = db.scalar(select(func.count()).select_from(SysDictType).where(*conditions)) or 0
    rows = db.scalars(select(SysDictType).where(*conditions).order_by(SysDictType.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return DictTypeListResponse(typeList=[_dict_type_response(row) for row in rows], total=total)


def get_dict_items(db: Session, dict_type_id: int) -> DictItemListResponse:
    rows = db.scalars(
        select(SysDictItem)
        .where(SysDictItem.dict_type_id == dict_type_id, SysDictItem.deleted == 0)
        .order_by(SysDictItem.sort_order, SysDictItem.id)
    ).all()
    return DictItemListResponse(itemList=[_dict_item_response(row) for row in rows])


def save_dict_item(db: Session, dict_type_id: int, payload: DictItemCreate) -> DictItemResponse:
    exists = db.scalar(select(SysDictType.id).where(SysDictType.id == dict_type_id, SysDictType.deleted == 0))
    if not exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="字典类型不存在")
    row = SysDictItem(
        dict_type_id=dict_type_id,
        item_label=payload.item_label,
        item_value=payload.item_value,
        sort_order=payload.sort_order,
        status=payload.status,
        deleted=0,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _dict_item_response(row)


def get_configs(db: Session, keyword: str | None) -> ConfigListResponse:
    conditions = []
    if keyword:
        conditions.append(SysConfig.config_name.like(f"%{keyword}%"))
    rows = db.scalars(select(SysConfig).where(*conditions).order_by(SysConfig.id)).all()
    return ConfigListResponse(configList=[ConfigResponse(id=row.id, configKey=row.config_key, configValue=row.config_value, configName=row.config_name) for row in rows])


def update_config(db: Session, config_id: int, value: str | None) -> ConfigResponse:
    row = db.get(SysConfig, config_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="配置不存在")
    row.config_value = value
    db.commit()
    db.refresh(row)
    return ConfigResponse(id=row.id, configKey=row.config_key, configValue=row.config_value, configName=row.config_name)


def get_operation_logs(db: Session, module_name: str | None, operation_type: str | None, start_date: date | None, end_date: date | None, page: int, page_size: int) -> OperationLogListResponse:
    conditions = []
    if module_name:
        conditions.append(SysOperationLog.module_name == module_name)
    if operation_type:
        conditions.append(SysOperationLog.operation_type == operation_type)
    if start_date:
        conditions.append(SysOperationLog.operated_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        conditions.append(SysOperationLog.operated_at <= datetime.combine(end_date, datetime.max.time()))
    total = db.scalar(select(func.count()).select_from(SysOperationLog).where(*conditions)) or 0
    rows = db.scalars(select(SysOperationLog).where(*conditions).order_by(SysOperationLog.operated_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return OperationLogListResponse(
        logList=[OperationLogResponse(id=row.id, userId=row.user_id, employeeId=row.employee_id, moduleName=row.module_name, operationType=row.operation_type, operatedAt=row.operated_at) for row in rows],
        total=total,
    )


def get_login_logs(db: Session, username: str | None, login_result: str | None, start_date: date | None, end_date: date | None, page: int, page_size: int) -> LoginLogListResponse:
    conditions = []
    if username:
        conditions.append(SysLoginLog.username.like(f"%{username}%"))
    if login_result:
        conditions.append(SysLoginLog.login_result == login_result)
    if start_date:
        conditions.append(SysLoginLog.logged_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        conditions.append(SysLoginLog.logged_at <= datetime.combine(end_date, datetime.max.time()))
    total = db.scalar(select(func.count()).select_from(SysLoginLog).where(*conditions)) or 0
    rows = db.scalars(select(SysLoginLog).where(*conditions).order_by(SysLoginLog.logged_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return LoginLogListResponse(
        logList=[LoginLogResponse(id=row.id, username=row.username, userId=row.user_id, loginResult=row.login_result, loggedAt=row.logged_at) for row in rows],
        total=total,
    )
