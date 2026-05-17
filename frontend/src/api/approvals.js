// 审批前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getApprovalTypesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.status) query.set('status', params.status)
  return request(`/api/approval/types?${query.toString()}`)
}

export function createApprovalTypeApi(payload) {
  return request('/api/approval/types', { method: 'POST', body: JSON.stringify(payload) })
}

export function updateApprovalTypeApi(id, payload) {
  return request(`/api/approval/types/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function deleteApprovalTypeApi(id) {
  return request(`/api/approval/types/${id}`, { method: 'DELETE' })
}

export function submitApprovalApi(payload) {
  return request('/api/approvals', { method: 'POST', body: JSON.stringify(payload) })
}

export function getApprovalsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.typeId) query.set('typeId', params.typeId)
  if (params.status) query.set('status', params.status)
  if (params.applicantId) query.set('applicantId', params.applicantId)
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  return request(`/api/approvals?${query.toString()}`)
}

export function getMyApprovalsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.typeId) query.set('typeId', params.typeId)
  if (params.status) query.set('status', params.status)
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  return request(`/api/approvals/my?${query.toString()}`)
}

export function getTodoApprovalsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.typeId) query.set('typeId', params.typeId)
  if (params.status) query.set('status', params.status)
  return request(`/api/approvals/todo?${query.toString()}`)
}

export function getApprovalDetailApi(id) {
  return request(`/api/approvals/${id}`)
}

export function approveApprovalApi(id, payload) {
  return request(`/api/approvals/${id}/approve`, { method: 'POST', body: JSON.stringify(payload) })
}

export function rejectApprovalApi(id, payload) {
  return request(`/api/approvals/${id}/reject`, { method: 'POST', body: JSON.stringify(payload) })
}

export function withdrawApprovalApi(id, payload) {
  return request(`/api/approvals/${id}/withdraw`, { method: 'POST', body: JSON.stringify(payload) })
}

export function transferApprovalApi(id, payload) {
  return request(`/api/approvals/${id}/transfer`, { method: 'POST', body: JSON.stringify(payload) })
}
