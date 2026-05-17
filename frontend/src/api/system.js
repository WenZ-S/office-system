// 系统管理前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getDictTypesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.status) query.set('status', params.status)
  return request(`/api/dicts/types?${query.toString()}`)
}

export function getDictItemsApi(typeId) {
  return request(`/api/dicts/types/${typeId}/items`)
}

export function saveDictItemApi(typeId, payload) {
  return request(`/api/dicts/types/${typeId}/items`, {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function getConfigsApi(params = {}) {
  const query = new URLSearchParams()
  if (params.keyword) query.set('keyword', params.keyword)
  return request(`/api/configs?${query.toString()}`)
}

export function updateConfigApi(id, payload) {
  return request(`/api/configs/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function getOperationLogsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.moduleName) query.set('moduleName', params.moduleName)
  if (params.operationType) query.set('operationType', params.operationType)
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  return request(`/api/logs/operations?${query.toString()}`)
}

export function getLoginLogsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.username) query.set('username', params.username)
  if (params.loginResult) query.set('loginResult', params.loginResult)
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  return request(`/api/logs/logins?${query.toString()}`)
}
