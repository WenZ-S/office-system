# 文件数据契约：定义 API 入参和出参，前后端字段名通过 alias 保持一致。
from pydantic import BaseModel, Field


class FolderCreate(BaseModel):
    parent_id: int = Field(alias="parentId", ge=0)
    folder_name: str = Field(alias="folderName", min_length=1, max_length=200)


class FolderResponse(BaseModel):
    id: int
    parent_id: int = Field(alias="parentId")
    folder_name: str = Field(alias="folderName")
    owner_id: int = Field(alias="ownerId")
    status: str


class FolderTreeNode(FolderResponse):
    children: list["FolderTreeNode"] = []


class FolderTreeResponse(BaseModel):
    folder_tree: list[FolderTreeNode] = Field(alias="folderTree")


class FileResponse(BaseModel):
    id: int
    folder_id: int = Field(alias="folderId")
    file_name: str = Field(alias="fileName")
    file_size: int = Field(alias="fileSize")
    storage_path: str = Field(alias="storagePath")
    owner_id: int = Field(alias="ownerId")
    status: str


class FileListResponse(BaseModel):
    file_list: list[FileResponse] = Field(alias="fileList")
    total: int


class FilePermissionPayload(BaseModel):
    subject_type: str = Field(alias="subjectType")
    subject_id: int = Field(alias="subjectId")
    permission_type: str = Field(alias="permissionType")


class FilePermissionSave(BaseModel):
    permissions: list[FilePermissionPayload]
