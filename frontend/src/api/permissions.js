// 权限前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

function toQuery(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 20)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.status) query.set('status', params.status)
  return query.toString()
}

export function getUsersApi(params) {
  return request(`/api/users?${toQuery(params)}`)
}

export function getUnboundEmployeesApi(params) {
  return request(`/api/users/unbound-employees?${toQuery(params)}`)
}

export function createUserApi(payload) {
  return request('/api/users', { method: 'POST', body: JSON.stringify(payload) })
}

export function updateUserApi(id, payload) {
  return request(`/api/users/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function resetUserPasswordApi(id, payload) {
  return request(`/api/users/${id}/password`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function assignUserRolesApi(id, payload) {
  return request(`/api/users/${id}/roles`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function getRolesApi(params) {
  return request(`/api/roles?${toQuery(params)}`)
}

export function createRoleApi(payload) {
  return request('/api/roles', { method: 'POST', body: JSON.stringify(payload) })
}

export function updateRoleApi(id, payload) {
  return request(`/api/roles/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function deleteRoleApi(id) {
  return request(`/api/roles/${id}`, { method: 'DELETE' })
}

export function getMenuTreeApi() {
  return request('/api/menus/tree')
}

export function assignRoleMenusApi(id, payload) {
  return request(`/api/roles/${id}/menus`, { method: 'PUT', body: JSON.stringify(payload) })
}
