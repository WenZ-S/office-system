# 文件服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.deps import get_current_role_codes
from app.models.entities import FileFolder, FileInfo, FilePermission, FileVersion, OrgEmployee, SysUser, SysUserRole
from app.schemas.file import FileListResponse, FilePermissionPayload, FileResponse, FolderCreate, FolderResponse, FolderTreeNode, FolderTreeResponse

UPLOAD_ROOT = Path(__file__).resolve().parents[2] / "uploads"


def _folder_response(row: FileFolder) -> FolderResponse:
    return FolderResponse(id=row.id, parentId=row.parent_id, folderName=row.folder_name, ownerId=row.owner_id, status=row.status)


def _file_response(row: FileInfo) -> FileResponse:
    return FileResponse(
        id=row.id,
        folderId=row.folder_id,
        fileName=row.file_name,
        fileSize=row.file_size,
        storagePath=row.storage_path,
        ownerId=row.owner_id,
        status=row.status,
    )


def _employee_dept_id(db: Session, employee_id: int) -> int | None:
    employee = db.get(OrgEmployee, employee_id)
    if not employee or employee.deleted != 0:
        return None
    return employee.dept_id


def _file_permission_conditions(file_id, folder_id, current_user: SysUser, role_ids: list[int], dept_id: int | None):
    subjects = [
        (FilePermission.subject_type == "USER") & (FilePermission.subject_id == current_user.employee_id),
    ]
    if role_ids:
        subjects.append((FilePermission.subject_type == "ROLE") & (FilePermission.subject_id.in_(role_ids)))
    if dept_id is not None:
        subjects.append((FilePermission.subject_type == "DEPT") & (FilePermission.subject_id == dept_id))

    target_filter = (FilePermission.target_type == "FILE") & (FilePermission.target_id == file_id)
    if folder_id is not None:
        target_filter = or_(target_filter, (FilePermission.target_type == "FOLDER") & (FilePermission.target_id == folder_id))

    return target_filter, or_(*subjects)


def _has_file_permission(db: Session, file_info: FileInfo, current_user: SysUser, allow_write: bool = False) -> bool:
    role_codes = get_current_role_codes(current_user, db)
    if role_codes.intersection({"ADMIN", "HR_ADMIN"}):
        return True
    if file_info.owner_id == current_user.employee_id:
        return True

    # 文件授权面向员工、角色、部门。角色 ID 从用户角色表读取，部门从员工档案读取，避免信任前端传参。
    user_role_ids = list(db.scalars(select(SysUserRole.role_id).where(SysUserRole.user_id == current_user.id)).all())
    dept_id = _employee_dept_id(db, current_user.employee_id)
    target_filter, subject_filter = _file_permission_conditions(file_info.id, file_info.folder_id, current_user, user_role_ids, dept_id)
    permission_types = ["WRITE"] if allow_write else ["READ", "WRITE"]
    permission_exists = db.scalar(
        select(FilePermission.id).where(
            target_filter,
            subject_filter,
            FilePermission.permission_type.in_(permission_types),
        )
    )
    return bool(permission_exists)


def _visible_file_ids_stmt(db: Session, current_user: SysUser):
    role_codes = get_current_role_codes(current_user, db)
    if role_codes.intersection({"ADMIN", "HR_ADMIN"}):
        return None

    user_role_ids = list(db.scalars(select(SysUserRole.role_id).where(SysUserRole.user_id == current_user.id)).all())
    dept_id = _employee_dept_id(db, current_user.employee_id)
    subjects = [
        (FilePermission.subject_type == "USER") & (FilePermission.subject_id == current_user.employee_id),
    ]
    if user_role_ids:
        subjects.append((FilePermission.subject_type == "ROLE") & (FilePermission.subject_id.in_(user_role_ids)))
    if dept_id is not None:
        subjects.append((FilePermission.subject_type == "DEPT") & (FilePermission.subject_id == dept_id))

    direct_file_ids = select(FilePermission.target_id).where(
        FilePermission.target_type == "FILE",
        FilePermission.permission_type.in_(["READ", "WRITE"]),
        or_(*subjects),
    )
    folder_ids = select(FilePermission.target_id).where(
        FilePermission.target_type == "FOLDER",
        FilePermission.permission_type.in_(["READ", "WRITE"]),
        or_(*subjects),
    )
    folder_file_ids = select(FileInfo.id).where(FileInfo.folder_id.in_(folder_ids))
    return or_(
        FileInfo.owner_id == current_user.employee_id,
        FileInfo.id.in_(direct_file_ids),
        FileInfo.id.in_(folder_file_ids),
    )


def get_folder_tree(db: Session) -> FolderTreeResponse:
    folders = db.scalars(select(FileFolder).where(FileFolder.deleted == 0).order_by(FileFolder.parent_id, FileFolder.id)).all()
    node_map = {
        folder.id: FolderTreeNode(
            id=folder.id,
            parentId=folder.parent_id,
            folderName=folder.folder_name,
            ownerId=folder.owner_id,
            status=folder.status,
            children=[],
        )
        for folder in folders
    }
    roots: list[FolderTreeNode] = []
    for folder in folders:
        node = node_map[folder.id]
        parent = node_map.get(folder.parent_id)
        if parent:
            parent.children.append(node)
        else:
            roots.append(node)
    return FolderTreeResponse(folderTree=roots)


def create_folder(db: Session, payload: FolderCreate, owner_id: int) -> FolderResponse:
    if payload.parent_id:
        parent = db.get(FileFolder, payload.parent_id)
        if not parent or parent.deleted != 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="上级文件夹不存在")

    folder = FileFolder(parent_id=payload.parent_id, folder_name=payload.folder_name, owner_id=owner_id, status="ACTIVE", deleted=0)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return _folder_response(folder)


def get_files(
    db: Session,
    folder_id: int | None,
    keyword: str | None,
    page: int,
    page_size: int,
    current_user: SysUser,
) -> FileListResponse:
    conditions = [FileInfo.deleted == 0, FileInfo.status == "ACTIVE"]
    visible_condition = _visible_file_ids_stmt(db, current_user)
    if visible_condition is not None:
        conditions.append(visible_condition)
    if folder_id is not None:
        conditions.append(FileInfo.folder_id == folder_id)
    if keyword:
        conditions.append(FileInfo.file_name.like(f"%{keyword}%"))

    total = db.scalar(select(func.count()).select_from(FileInfo).where(*conditions)) or 0
    rows = db.scalars(
        select(FileInfo)
        .where(*conditions)
        .order_by(FileInfo.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return FileListResponse(fileList=[_file_response(row) for row in rows], total=total)


def save_upload(db: Session, folder_id: int, upload_file: UploadFile, owner_id: int) -> FileResponse:
    folder = db.get(FileFolder, folder_id)
    if not folder or folder.deleted != 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件夹不存在")

    UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
    original_name = upload_file.filename or "upload.bin"
    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    target = UPLOAD_ROOT / stored_name

    with target.open("wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)

    file_info = FileInfo(
        folder_id=folder_id,
        file_name=original_name,
        file_size=target.stat().st_size,
        storage_path=str(target),
        owner_id=owner_id,
        status="ACTIVE",
        deleted=0,
    )
    db.add(file_info)
    db.flush()
    db.add(FileVersion(file_id=file_info.id, version_no=1, storage_path=str(target), uploaded_by=owner_id, uploaded_at=datetime.now()))
    db.commit()
    db.refresh(file_info)
    return _file_response(file_info)


def get_download_file(db: Session, file_id: int, current_user: SysUser) -> FileInfo:
    file_info = db.get(FileInfo, file_id)
    if not file_info or file_info.deleted != 0 or file_info.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
    if not _has_file_permission(db, file_info, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权下载该文件")
    if not Path(file_info.storage_path).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件存储不存在")
    return file_info


def delete_file(db: Session, file_id: int, current_user: SysUser) -> None:
    file_info = db.get(FileInfo, file_id)
    if not file_info or file_info.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
    role_codes = get_current_role_codes(current_user, db)
    if file_info.owner_id != current_user.employee_id and not role_codes.intersection({"ADMIN", "HR_ADMIN"}):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除该文件")
    file_info.status = "RECYCLED"
    file_info.deleted = 1
    db.commit()


def save_permissions(db: Session, file_id: int, permissions: list[FilePermissionPayload]) -> None:
    file_info = db.get(FileInfo, file_id)
    if not file_info or file_info.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
    db.query(FilePermission).filter(FilePermission.target_type == "FILE", FilePermission.target_id == file_id).delete()
    for item in permissions:
        db.add(
            FilePermission(
                target_type="FILE",
                target_id=file_id,
                subject_type=item.subject_type,
                subject_id=item.subject_id,
                permission_type=item.permission_type,
            )
        )
    db.commit()
