from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.entities import SysRole, SysUser, SysUserRole
from app.services.auth_service import get_user_by_id


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> SysUser:
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已失效")

    user = get_user_by_id(db, int(user_id))
    if not user or user.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不可用")
    return user


def get_current_role_codes(user: SysUser, db: Session) -> set[str]:
    stmt = (
        select(SysRole.role_code)
        .join(SysUserRole, SysUserRole.role_id == SysRole.id)
        .where(
            SysUserRole.user_id == user.id,
            SysRole.deleted == 0,
            SysRole.status == "ACTIVE",
        )
    )
    return set(db.scalars(stmt).all())


def require_roles(*role_codes: str) -> Callable[[SysUser, Session], SysUser]:
    allowed = set(role_codes)

    def dependency(
        current_user: SysUser = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> SysUser:
        current_roles = get_current_role_codes(current_user, db)
        if not current_roles.intersection(allowed):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无访问权限")
        return current_user

    return dependency
