# 文件服务层：承载业务规则、数据查询和状态变更，路由层不应重复这些判断。
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import FileFolder, FileInfo, FilePermission, FileVersion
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


def get_files(db: Session, folder_id: int | None, keyword: str | None, page: int, page_size: int) -> FileListResponse:
    conditions = [FileInfo.deleted == 0, FileInfo.status == "ACTIVE"]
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


def get_download_file(db: Session, file_id: int) -> FileInfo:
    file_info = db.get(FileInfo, file_id)
    if not file_info or file_info.deleted != 0 or file_info.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
    if not Path(file_info.storage_path).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件存储不存在")
    return file_info


def delete_file(db: Session, file_id: int) -> None:
    file_info = db.get(FileInfo, file_id)
    if not file_info or file_info.deleted != 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文件不存在")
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
