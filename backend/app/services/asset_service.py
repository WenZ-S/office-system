# 资产服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
# 阅读提示：先看 get_assets/get_my_assets 理解数据范围，再看 operate_asset 和 submit_check_details 理解资产状态流转。
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.entities import AssetCheck, AssetCheckDetail, AssetInfo, AssetOperationRecord
from app.schemas.asset import (
    AssetCheckCreate,
    AssetCheckListResponse,
    AssetCheckResponse,
    AssetCreate,
    AssetDetailResponse,
    AssetListResponse,
    AssetRecordResponse,
    AssetResponse,
    AssetUpdate,
)


def _asset_response(row: AssetInfo) -> AssetResponse:
    return AssetResponse(
        id=row.id,
        assetNo=row.asset_no,
        assetName=row.asset_name,
        assetType=row.asset_type,
        status=row.status,
        responsibleEmployeeId=row.responsible_employee_id,
        deptId=row.dept_id,
    )


def _record_response(row: AssetOperationRecord) -> AssetRecordResponse:
    return AssetRecordResponse(
        id=row.id,
        assetId=row.asset_id,
        operationType=row.operation_type,
        beforeStatus=row.before_status,
        afterStatus=row.after_status,
        employeeId=row.employee_id,
        operatedBy=row.operated_by,
        operatedAt=row.operated_at,
    )


def _check_response(row: AssetCheck) -> AssetCheckResponse:
    return AssetCheckResponse(id=row.id, checkNo=row.check_no, checkName=row.check_name, deptId=row.dept_id, status=row.status)


def get_assets(db: Session, keyword: str | None, asset_type: str | None, status_value: str | None, dept_id: int | None, page: int, page_size: int) -> AssetListResponse:
    conditions = [AssetInfo.deleted == 0]
    if keyword:
        like_value = f"%{keyword}%"
        conditions.append(or_(AssetInfo.asset_no.like(like_value), AssetInfo.asset_name.like(like_value)))
    if asset_type:
        conditions.append(AssetInfo.asset_type == asset_type)
    if status_value:
        conditions.append(AssetInfo.status == status_value)
    if dept_id:
        conditions.append(AssetInfo.dept_id == dept_id)

    total = db.scalar(select(func.count()).select_from(AssetInfo).where(*conditions)) or 0
    rows = db.scalars(select(AssetInfo).where(*conditions).order_by(AssetInfo.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return AssetListResponse(assetList=[_asset_response(row) for row in rows], total=total)


def get_my_assets(db: Session, employee_id: int, status_value: str | None, page: int, page_size: int) -> AssetListResponse:
    conditions = [AssetInfo.deleted == 0, AssetInfo.responsible_employee_id == employee_id]
    if status_value:
        conditions.append(AssetInfo.status == status_value)

    total = db.scalar(select(func.count()).select_from(AssetInfo).where(*conditions)) or 0
    rows = db.scalars(select(AssetInfo).where(*conditions).order_by(AssetInfo.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return AssetListResponse(assetList=[_asset_response(row) for row in rows], total=total)


def get_asset_detail(db: Session, asset_id: int) -> AssetDetailResponse:
    asset = db.get(AssetInfo, asset_id)
    if not asset or asset.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资产不存在")
    records = db.scalars(select(AssetOperationRecord).where(AssetOperationRecord.asset_id == asset_id).order_by(AssetOperationRecord.operated_at.desc())).all()
    return AssetDetailResponse(asset=_asset_response(asset), records=[_record_response(row) for row in records])


def create_asset(db: Session, payload: AssetCreate) -> AssetResponse:
    exists = db.scalar(select(AssetInfo.id).where(AssetInfo.asset_no == payload.asset_no, AssetInfo.deleted == 0))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="资产编号已存在")
    asset = AssetInfo(
        asset_no=payload.asset_no,
        asset_name=payload.asset_name,
        asset_type=payload.asset_type,
        status=payload.status,
        responsible_employee_id=None,
        dept_id=payload.dept_id,
        deleted=0,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return _asset_response(asset)


def update_asset(db: Session, asset_id: int, payload: AssetUpdate) -> AssetResponse:
    asset = db.get(AssetInfo, asset_id)
    if not asset or asset.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资产不存在")
    asset.asset_name = payload.asset_name
    asset.asset_type = payload.asset_type
    asset.status = payload.status
    asset.dept_id = payload.dept_id
    asset.responsible_employee_id = payload.responsible_employee_id
    db.commit()
    db.refresh(asset)
    return _asset_response(asset)


def _record_operation(db: Session, asset: AssetInfo, operation_type: str, before_status: str | None, employee_id: int | None, operated_by: int) -> None:
    db.add(
        AssetOperationRecord(
            asset_id=asset.id,
            operation_type=operation_type,
            before_status=before_status,
            after_status=asset.status,
            employee_id=employee_id,
            operated_by=operated_by,
            operated_at=datetime.now(),
        )
    )


def operate_asset(db: Session, asset_id: int, operation_type: str, operated_by: int, employee_id: int | None = None, dept_id: int | None = None) -> None:
    asset = db.get(AssetInfo, asset_id)
    if not asset or asset.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资产不存在")
    before = asset.status
    if operation_type == "ALLOCATE":
        asset.status = "IN_USE"
        asset.responsible_employee_id = employee_id
        asset.dept_id = dept_id
    elif operation_type == "RETURN":
        asset.status = "IDLE"
        asset.responsible_employee_id = None
    elif operation_type == "REPAIR":
        asset.status = "REPAIRING"
    elif operation_type == "SCRAP":
        asset.status = "SCRAPPED"
    _record_operation(db, asset, operation_type, before, employee_id, operated_by)
    db.commit()


def get_checks(db: Session, dept_id: int | None, status_value: str | None, page: int, page_size: int) -> AssetCheckListResponse:
    conditions = [AssetCheck.deleted == 0]
    if dept_id:
        conditions.append(AssetCheck.dept_id == dept_id)
    if status_value:
        conditions.append(AssetCheck.status == status_value)
    total = db.scalar(select(func.count()).select_from(AssetCheck).where(*conditions)) or 0
    rows = db.scalars(select(AssetCheck).where(*conditions).order_by(AssetCheck.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return AssetCheckListResponse(checkList=[_check_response(row) for row in rows], total=total)


def create_check(db: Session, payload: AssetCheckCreate) -> AssetCheckResponse:
    prefix = f"CK{date.today().strftime('%Y%m%d')}"
    count = db.scalar(select(func.count()).select_from(AssetCheck).where(AssetCheck.check_no.like(f"{prefix}%"))) or 0
    row = AssetCheck(check_no=f"{prefix}{count + 1:03d}", check_name=payload.check_name, dept_id=payload.dept_id, status="PROCESSING", deleted=0)
    db.add(row)
    db.commit()
    db.refresh(row)
    return _check_response(row)


def submit_check_details(db: Session, check_id: int, details, checked_by: int) -> None:
    check = db.get(AssetCheck, check_id)
    if not check or check.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="盘点不存在")
    db.query(AssetCheckDetail).filter(AssetCheckDetail.check_id == check_id).delete()
    for item in details:
        db.add(AssetCheckDetail(check_id=check_id, asset_id=item.asset_id, actual_status=item.actual_status, result=item.result, checked_by=checked_by))
    check.status = "COMPLETED"
    db.commit()
