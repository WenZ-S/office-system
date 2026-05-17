// 资产前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getAssetsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.assetType) query.set('assetType', params.assetType)
  if (params.status) query.set('status', params.status)
  if (params.deptId) query.set('deptId', params.deptId)
  return request(`/api/assets?${query.toString()}`)
}

export function getMyAssetsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.status) query.set('status', params.status)
  return request(`/api/assets/my?${query.toString()}`)
}

export function getAssetDetailApi(id) {
  return request(`/api/assets/${id}`)
}

export function createAssetApi(payload) {
  return request('/api/assets', { method: 'POST', body: JSON.stringify(payload) })
}

export function updateAssetApi(id, payload) {
  return request(`/api/assets/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function assignAssetApi(id, payload) {
  return request(`/api/assets/${id}/assign`, { method: 'POST', body: JSON.stringify(payload) })
}

export function returnAssetApi(id, payload) {
  return request(`/api/assets/${id}/return`, { method: 'POST', body: JSON.stringify(payload) })
}

export function repairAssetApi(id, payload) {
  return request(`/api/assets/${id}/repair`, { method: 'POST', body: JSON.stringify(payload) })
}

export function scrapAssetApi(id, payload) {
  return request(`/api/assets/${id}/scrap`, { method: 'POST', body: JSON.stringify(payload) })
}

export function getAssetChecksApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.deptId) query.set('deptId', params.deptId)
  if (params.status) query.set('status', params.status)
  return request(`/api/assets/checks?${query.toString()}`)
}

export function createAssetCheckApi(payload) {
  return request('/api/assets/checks', { method: 'POST', body: JSON.stringify(payload) })
}

export function submitAssetCheckDetailsApi(id, payload) {
  return request(`/api/assets/checks/${id}/details`, { method: 'POST', body: JSON.stringify(payload) })
}
