// 组织架构前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getDepartmentTreeApi(params = {}) {
  const query = new URLSearchParams()
  if (params.status) {
    query.set('status', params.status)
  }
  const suffix = query.toString() ? `?${query.toString()}` : ''
  return request(`/api/departments/tree${suffix}`)
}

export function createDepartmentApi(payload) {
  return request('/api/departments', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function updateDepartmentApi(id, payload) {
  return request(`/api/departments/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function deleteDepartmentApi(id) {
  return request(`/api/departments/${id}`, {
    method: 'DELETE'
  })
}

export function getPositionsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 20)
  if (params.deptId) {
    query.set('deptId', params.deptId)
  }
  if (params.status) {
    query.set('status', params.status)
  }
  return request(`/api/positions?${query.toString()}`)
}

export function createPositionApi(payload) {
  return request('/api/positions', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function updatePositionApi(id, payload) {
  return request(`/api/positions/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function deletePositionApi(id) {
  return request(`/api/positions/${id}`, {
    method: 'DELETE'
  })
}
