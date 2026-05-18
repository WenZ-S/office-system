# 文件路由层：只做 HTTP 入参、权限依赖和响应模型声明，具体规则下沉到 services/file_service.py。
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from fastapi.responses import FileResponse as DownloadResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_roles
from app.models.entities import SysUser
from app.schemas.common import SuccessResponse
from app.schemas.file import FileListResponse, FilePermissionSave, FileResponse, FolderCreate, FolderResponse, FolderTreeResponse
from app.services.file_service import create_folder, delete_file, get_download_file, get_files, get_folder_tree, save_permissions, save_upload

router = APIRouter(prefix="/api/files", tags=["文件"])


@router.get("/folders/tree", response_model=FolderTreeResponse)
def folder_tree_api(
    _: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FolderTreeResponse:
    return get_folder_tree(db)


@router.post("/folders", response_model=FolderResponse)
def create_folder_api(
    payload: FolderCreate,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FolderResponse:
    return create_folder(db, payload, current_user.employee_id)


@router.get("", response_model=FileListResponse)
def list_files_api(
    folder_id: int | None = Query(default=None, alias="folderId"),
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileListResponse:
    return get_files(db, folder_id, keyword, page, page_size, current_user)


@router.post("/upload", response_model=FileResponse)
def upload_file_api(
    folder_id: int = Form(alias="folderId"),
    file: UploadFile = File(...),
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    return save_upload(db, folder_id, file, current_user.employee_id)


@router.get("/{file_id}/download")
def download_file_api(
    file_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DownloadResponse:
    file_info = get_download_file(db, file_id, current_user)
    filename = quote(file_info.file_name)
    return DownloadResponse(
        path=file_info.storage_path,
        filename=file_info.file_name,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"},
    )


@router.delete("/{file_id}", response_model=SuccessResponse)
def delete_file_api(
    file_id: int,
    current_user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    delete_file(db, file_id, current_user)
    return SuccessResponse()


@router.put("/{file_id}/permissions", response_model=SuccessResponse)
def save_file_permissions_api(
    file_id: int,
    payload: FilePermissionSave,
    _: SysUser = Depends(require_roles("ADMIN", "HR_ADMIN")),
    db: Session = Depends(get_db),
) -> SuccessResponse:
    save_permissions(db, file_id, payload.permissions)
    return SuccessResponse()
