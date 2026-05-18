# 公告服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.deps import get_current_role_codes
from app.models.entities import NoticeAnnouncement, NoticeReadRecord, NoticeScope, OrgEmployee, SysUser, SysUserRole
from app.schemas.notice import NoticeCreate, NoticeDetailResponse, NoticeListResponse, NoticeResponse, NoticeScopeResponse, NoticeUpdate


def _notice_response(row: NoticeAnnouncement) -> NoticeResponse:
    return NoticeResponse(
        id=row.id,
        title=row.title,
        noticeType=row.notice_type,
        content=row.content,
        status=row.status,
        publishAt=row.publish_at,
        createdBy=row.created_by,
    )


def _scope_response(row: NoticeScope) -> NoticeScopeResponse:
    return NoticeScopeResponse(id=row.id, noticeId=row.notice_id, scopeType=row.scope_type, scopeId=row.scope_id)


def _notice_visible_condition(db: Session, current_user: SysUser):
    role_codes = get_current_role_codes(current_user, db)
    if role_codes.intersection({"ADMIN", "HR_ADMIN"}):
        return None

    employee = db.get(OrgEmployee, current_user.employee_id)
    dept_id = employee.dept_id if employee and employee.deleted == 0 else None
    role_ids = list(db.scalars(select(SysUserRole.role_id).where(SysUserRole.user_id == current_user.id)).all())

    scope_conditions = [NoticeScope.scope_type == "ALL"]
    if dept_id is not None:
        scope_conditions.append((NoticeScope.scope_type == "DEPT") & (NoticeScope.scope_id == dept_id))
    if role_ids:
        scope_conditions.append((NoticeScope.scope_type == "ROLE") & (NoticeScope.scope_id.in_(role_ids)))
    scope_conditions.append((NoticeScope.scope_type == "USER") & (NoticeScope.scope_id == current_user.employee_id))

    visible_notice_ids = select(NoticeScope.notice_id).where(or_(*scope_conditions))
    return NoticeAnnouncement.id.in_(visible_notice_ids)


def _ensure_notice_visible(db: Session, notice: NoticeAnnouncement, current_user: SysUser) -> None:
    visible_condition = _notice_visible_condition(db, current_user)
    if visible_condition is None:
        return
    if notice.status != "PUBLISHED":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权查看该公告")
    visible = db.scalar(
        select(NoticeAnnouncement.id).where(
            NoticeAnnouncement.id == notice.id,
            visible_condition,
        )
    )
    if not visible:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权查看该公告")


def get_notices(
    db: Session,
    keyword: str | None,
    status_value: str | None,
    notice_type: str | None,
    page: int,
    page_size: int,
    current_user: SysUser,
) -> NoticeListResponse:
    conditions = [NoticeAnnouncement.deleted == 0]
    visible_condition = _notice_visible_condition(db, current_user)
    if visible_condition is not None:
        conditions.append(NoticeAnnouncement.status == "PUBLISHED")
        conditions.append(visible_condition)
    if keyword:
        conditions.append(NoticeAnnouncement.title.like(f"%{keyword}%"))
    if status_value:
        conditions.append(NoticeAnnouncement.status == status_value)
    if notice_type:
        conditions.append(NoticeAnnouncement.notice_type == notice_type)

    total = db.scalar(select(func.count()).select_from(NoticeAnnouncement).where(*conditions)) or 0
    rows = db.scalars(
        select(NoticeAnnouncement)
        .where(*conditions)
        .order_by(NoticeAnnouncement.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return NoticeListResponse(noticeList=[_notice_response(row) for row in rows], total=total)


def get_notice_detail(db: Session, notice_id: int, current_user: SysUser) -> NoticeDetailResponse:
    notice = db.get(NoticeAnnouncement, notice_id)
    if not notice or notice.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")
    _ensure_notice_visible(db, notice, current_user)

    scopes = db.scalars(select(NoticeScope).where(NoticeScope.notice_id == notice_id).order_by(NoticeScope.id)).all()
    return NoticeDetailResponse(notice=_notice_response(notice), scope=[_scope_response(row) for row in scopes])


def _save_scopes(db: Session, notice_id: int, scopes) -> None:
    db.query(NoticeScope).filter(NoticeScope.notice_id == notice_id).delete()
    if scopes:
        for item in scopes:
            db.add(NoticeScope(notice_id=notice_id, scope_type=item.scope_type, scope_id=item.scope_id))
    else:
        db.add(NoticeScope(notice_id=notice_id, scope_type="ALL", scope_id=None))


def create_notice(db: Session, payload: NoticeCreate, employee_id: int) -> NoticeResponse:
    notice = NoticeAnnouncement(
        title=payload.title,
        notice_type=payload.notice_type,
        content=payload.content,
        status=payload.status,
        publish_at=payload.publish_at,
        created_by=employee_id,
        deleted=0,
    )
    db.add(notice)
    db.flush()
    _save_scopes(db, notice.id, payload.scope)
    db.commit()
    db.refresh(notice)
    return _notice_response(notice)


def update_notice(db: Session, notice_id: int, payload: NoticeUpdate) -> NoticeResponse:
    notice = db.get(NoticeAnnouncement, notice_id)
    if not notice or notice.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")

    notice.title = payload.title
    notice.notice_type = payload.notice_type
    notice.content = payload.content
    notice.status = payload.status
    notice.publish_at = payload.publish_at
    _save_scopes(db, notice_id, payload.scope)
    db.commit()
    db.refresh(notice)
    return _notice_response(notice)


def delete_notice(db: Session, notice_id: int) -> None:
    notice = db.get(NoticeAnnouncement, notice_id)
    if not notice or notice.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")
    notice.deleted = 1
    db.commit()


def read_notice(db: Session, notice_id: int, current_user: SysUser) -> None:
    notice = db.get(NoticeAnnouncement, notice_id)
    if not notice or notice.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")
    _ensure_notice_visible(db, notice, current_user)

    record = db.scalar(
        select(NoticeReadRecord).where(
            NoticeReadRecord.notice_id == notice_id,
            NoticeReadRecord.employee_id == current_user.employee_id,
        )
    )
    now = datetime.now()
    if record:
        record.read_at = record.read_at or now
        record.confirmed_at = now
    else:
        db.add(NoticeReadRecord(notice_id=notice_id, employee_id=current_user.employee_id, read_at=now, confirmed_at=now))
    db.commit()
