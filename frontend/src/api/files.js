// 文件前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { getToken, request } from './http'

export function getFolderTreeApi() {
  return request('/api/files/folders/tree')
}

export function createFolderApi(payload) {
  return request('/api/files/folders', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function getFilesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.folderId !== undefined && params.folderId !== '') query.set('folderId', params.folderId)
  if (params.keyword) query.set('keyword', params.keyword)
  return request(`/api/files?${query.toString()}`)
}

export function uploadFileApi(folderId, file) {
  const formData = new FormData()
  formData.append('folderId', folderId)
  formData.append('file', file)
  return request('/api/files/upload', {
    method: 'POST',
    body: formData
  })
}

export async function downloadFileApi(id) {
  const response = await fetch(`/api/files/${id}/download`, {
    headers: { Authorization: `Bearer ${getToken()}` }
  })
  if (!response.ok) throw new Error('下载失败')
  return response.blob()
}

export function deleteFileApi(id) {
  return request(`/api/files/${id}`, { method: 'DELETE' })
}

export function saveFilePermissionsApi(id, payload) {
  return request(`/api/files/${id}/permissions`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}
