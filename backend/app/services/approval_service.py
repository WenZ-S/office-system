# 审批服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
# 阅读提示：先看 submit_approval 创建实例和待办，再看 handle_task/transfer_task 理解审批流转。
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.deps import get_current_role_codes
from app.models.entities import ApprovalInstance, ApprovalRecord, ApprovalTask, ApprovalType, OrgEmployee, SysUser
from app.schemas.approval import (
    ApprovalDetailResponse,
    ApprovalListResponse,
    ApprovalRecordResponse,
    ApprovalResponse,
    ApprovalSubmit,
    ApprovalTaskResponse,
    ApprovalTypeCreate,
    ApprovalTypeListResponse,
    ApprovalTypeResponse,
    ApprovalTypeUpdate,
)


def _type_response(row: ApprovalType) -> ApprovalTypeResponse:
    return ApprovalTypeResponse(
        id=row.id,
        typeName=row.type_name,
        typeCode=row.type_code,
        formSchema=row.form_schema,
        flowConfig=row.flow_config,
        status=row.status,
    )


def _approval_response(row: ApprovalInstance) -> ApprovalResponse:
    return ApprovalResponse(
        id=row.id,
        instanceNo=row.instance_no,
        typeId=row.type_id,
        applicantId=row.applicant_id,
        title=row.title,
        formData=row.form_data,
        status=row.status,
        submittedAt=row.submitted_at,
        completedAt=row.completed_at,
    )


def _task_response(row: ApprovalTask) -> ApprovalTaskResponse:
    return ApprovalTaskResponse(
        id=row.id,
        instanceId=row.instance_id,
        nodeName=row.node_name,
        approverId=row.approver_id,
        status=row.status,
        handledAt=row.handled_at,
    )


def _record_response(row: ApprovalRecord) -> ApprovalRecordResponse:
    return ApprovalRecordResponse(
        id=row.id,
        instanceId=row.instance_id,
        taskId=row.task_id,
        operatorId=row.operator_id,
        action=row.action,
        comment=row.comment,
        operatedAt=row.operated_at,
    )


def get_approval_types(
    db: Session,
    keyword: str | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> ApprovalTypeListResponse:
    conditions = [ApprovalType.deleted == 0]
    if keyword:
        conditions.append(ApprovalType.type_name.like(f"%{keyword}%"))
    if status_value:
        conditions.append(ApprovalType.status == status_value)

    total = db.scalar(select(func.count()).select_from(ApprovalType).where(*conditions)) or 0
    rows = db.scalars(
        select(ApprovalType)
        .where(*conditions)
        .order_by(ApprovalType.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return ApprovalTypeListResponse(typeList=[_type_response(row) for row in rows], total=total)


def create_approval_type(db: Session, payload: ApprovalTypeCreate) -> ApprovalTypeResponse:
    exists = db.scalar(
        select(ApprovalType.id).where(ApprovalType.type_code == payload.type_code, ApprovalType.deleted == 0)
    )
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批类型编码已存在")

    row = ApprovalType(
        type_name=payload.type_name,
        type_code=payload.type_code,
        form_schema=payload.form_schema,
        flow_config=payload.flow_config,
        status=payload.status,
        deleted=0,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _type_response(row)


def update_approval_type(db: Session, type_id: int, payload: ApprovalTypeUpdate) -> ApprovalTypeResponse:
    row = db.get(ApprovalType, type_id)
    if not row or row.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审批类型不存在")

    row.type_name = payload.type_name
    row.form_schema = payload.form_schema
    row.flow_config = payload.flow_config
    row.status = payload.status
    db.commit()
    db.refresh(row)
    return _type_response(row)


def delete_approval_type(db: Session, type_id: int) -> None:
    row = db.get(ApprovalType, type_id)
    if not row or row.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审批类型不存在")

    used_count = db.scalar(
        select(func.count()).select_from(ApprovalInstance).where(
            ApprovalInstance.type_id == type_id,
            ApprovalInstance.deleted == 0,
        )
    ) or 0
    if used_count:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批类型已被使用，不能删除")

    row.deleted = 1
    db.commit()


def _next_instance_no(db: Session) -> str:
    prefix = f"AP{date.today().strftime('%Y%m%d')}"
    count = db.scalar(select(func.count()).select_from(ApprovalInstance).where(ApprovalInstance.instance_no.like(f"{prefix}%"))) or 0
    return f"{prefix}{count + 1:04d}"


def _get_first_approver(type_row: ApprovalType, applicant_id: int) -> int:
    config = type_row.flow_config or {}
    approvers = config.get("approvers") or []
    if approvers:
        return int(approvers[0])
    return applicant_id


def submit_approval(db: Session, payload: ApprovalSubmit, applicant_id: int) -> ApprovalResponse:
    type_row = db.get(ApprovalType, payload.type_id)
    if not type_row or type_row.deleted != 0 or type_row.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批类型不存在或已停用")

    now = datetime.now()
    approval = ApprovalInstance(
        instance_no=_next_instance_no(db),
        type_id=payload.type_id,
        applicant_id=applicant_id,
        title=payload.title,
        form_data=payload.form_data,
        status="PROCESSING",
        submitted_at=now,
        completed_at=None,
        deleted=0,
    )
    db.add(approval)
    db.flush()

    approver_id = _get_first_approver(type_row, applicant_id)
    task = ApprovalTask(
        instance_id=approval.id,
        node_name="审批",
        approver_id=approver_id,
        status="PENDING",
        handled_at=None,
    )
    db.add(task)
    db.add(
        ApprovalRecord(
            instance_id=approval.id,
            task_id=None,
            operator_id=applicant_id,
            action="SUBMIT",
            comment="提交审批",
            operated_at=now,
        )
    )
    db.commit()
    db.refresh(approval)
    return _approval_response(approval)


def get_approvals(
    db: Session,
    type_id: int | None,
    status_value: str | None,
    applicant_id: int | None,
    start_date: date | None,
    end_date: date | None,
    page: int,
    page_size: int,
) -> ApprovalListResponse:
    conditions = [ApprovalInstance.deleted == 0]
    if type_id:
        conditions.append(ApprovalInstance.type_id == type_id)
    if status_value:
        conditions.append(ApprovalInstance.status == status_value)
    if applicant_id:
        conditions.append(ApprovalInstance.applicant_id == applicant_id)
    if start_date:
        conditions.append(ApprovalInstance.submitted_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        conditions.append(ApprovalInstance.submitted_at <= datetime.combine(end_date, datetime.max.time()))

    total = db.scalar(select(func.count()).select_from(ApprovalInstance).where(*conditions)) or 0
    rows = db.scalars(
        select(ApprovalInstance)
        .where(*conditions)
        .order_by(ApprovalInstance.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return ApprovalListResponse(approvalList=[_approval_response(row) for row in rows], total=total)


def get_approval_todos(
    db: Session,
    approver_id: int,
    type_id: int | None,
    status_value: str | None,
    page: int,
    page_size: int,
) -> ApprovalListResponse:
    conditions = [
        ApprovalInstance.deleted == 0,
        ApprovalTask.approver_id == approver_id,
        ApprovalTask.status == "PENDING",
    ]
    if type_id:
        conditions.append(ApprovalInstance.type_id == type_id)
    if status_value:
        conditions.append(ApprovalInstance.status == status_value)

    base_stmt = (
        select(ApprovalInstance)
        .join(ApprovalTask, ApprovalTask.instance_id == ApprovalInstance.id)
        .where(*conditions)
    )
    total = db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0
    rows = db.scalars(
        base_stmt.order_by(ApprovalInstance.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return ApprovalListResponse(approvalList=[_approval_response(row) for row in rows], total=total)


def _can_view_approval_detail(db: Session, approval: ApprovalInstance, current_user: SysUser) -> bool:
    role_codes = get_current_role_codes(current_user, db)
    if role_codes.intersection({"ADMIN", "HR_ADMIN", "FINANCE"}):
        return True
    if approval.applicant_id == current_user.employee_id:
        return True

    task_exists = db.scalar(
        select(ApprovalTask.id).where(
            ApprovalTask.instance_id == approval.id,
            ApprovalTask.approver_id == current_user.employee_id,
        )
    )
    if task_exists:
        return True

    record_exists = db.scalar(
        select(ApprovalRecord.id).where(
            ApprovalRecord.instance_id == approval.id,
            ApprovalRecord.operator_id == current_user.employee_id,
        )
    )
    return bool(record_exists)


def get_approval_detail(db: Session, approval_id: int, current_user: SysUser) -> ApprovalDetailResponse:
    approval = db.get(ApprovalInstance, approval_id)
    if not approval or approval.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审批不存在")
    if not _can_view_approval_detail(db, approval, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权查看该审批")

    tasks = db.scalars(select(ApprovalTask).where(ApprovalTask.instance_id == approval_id).order_by(ApprovalTask.id)).all()
    records = db.scalars(
        select(ApprovalRecord).where(ApprovalRecord.instance_id == approval_id).order_by(ApprovalRecord.operated_at)
    ).all()
    return ApprovalDetailResponse(
        approval=_approval_response(approval),
        tasks=[_task_response(row) for row in tasks],
        records=[_record_response(row) for row in records],
    )


def _get_pending_task(db: Session, approval_id: int, operator_id: int | None = None) -> ApprovalTask:
    conditions = [ApprovalTask.instance_id == approval_id, ApprovalTask.status == "PENDING"]
    if operator_id:
        conditions.append(ApprovalTask.approver_id == operator_id)
    task = db.scalar(select(ApprovalTask).where(*conditions).order_by(ApprovalTask.id))
    if not task:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="没有可处理的审批任务")
    return task


def approve_approval(db: Session, approval_id: int, operator_id: int, comment: str | None) -> None:
    approval = db.get(ApprovalInstance, approval_id)
    if not approval or approval.deleted != 0 or approval.status != "PROCESSING":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批不可处理")

    now = datetime.now()
    task = _get_pending_task(db, approval_id, operator_id)
    task.status = "APPROVED"
    task.handled_at = now
    approval.status = "APPROVED"
    approval.completed_at = now
    db.add(ApprovalRecord(instance_id=approval_id, task_id=task.id, operator_id=operator_id, action="APPROVE", comment=comment, operated_at=now))
    db.commit()


def reject_approval(db: Session, approval_id: int, operator_id: int, comment: str | None) -> None:
    approval = db.get(ApprovalInstance, approval_id)
    if not approval or approval.deleted != 0 or approval.status != "PROCESSING":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批不可处理")

    now = datetime.now()
    task = _get_pending_task(db, approval_id, operator_id)
    task.status = "REJECTED"
    task.handled_at = now
    approval.status = "REJECTED"
    approval.completed_at = now
    db.add(ApprovalRecord(instance_id=approval_id, task_id=task.id, operator_id=operator_id, action="REJECT", comment=comment, operated_at=now))
    db.commit()


def withdraw_approval(db: Session, approval_id: int, operator_id: int, comment: str | None) -> None:
    approval = db.get(ApprovalInstance, approval_id)
    if not approval or approval.deleted != 0 or approval.status != "PROCESSING":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="审批不可撤回")
    if approval.applicant_id != operator_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只能撤回自己提交的审批")

    now = datetime.now()
    approval.status = "WITHDRAWN"
    approval.completed_at = now
    db.query(ApprovalTask).filter(ApprovalTask.instance_id == approval_id, ApprovalTask.status == "PENDING").update({"status": "SKIPPED", "handled_at": now})
    db.add(ApprovalRecord(instance_id=approval_id, task_id=None, operator_id=operator_id, action="WITHDRAW", comment=comment, operated_at=now))
    db.commit()


def transfer_approval(db: Session, approval_id: int, operator_id: int, target_employee_id: int, comment: str | None) -> None:
    target = db.get(OrgEmployee, target_employee_id)
    if not target or target.deleted != 0 or target.employee_status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="转交人不存在或不可用")

    now = datetime.now()
    task = _get_pending_task(db, approval_id, operator_id)
    task.status = "TRANSFERRED"
    task.handled_at = now
    new_task = ApprovalTask(instance_id=approval_id, node_name=task.node_name, approver_id=target_employee_id, status="PENDING", handled_at=None)
    db.add(new_task)
    db.add(ApprovalRecord(instance_id=approval_id, task_id=task.id, operator_id=operator_id, action="TRANSFER", comment=comment, operated_at=now))
    db.commit()
