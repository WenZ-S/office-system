// 员工前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { getToken, request } from './http'

export function getEmployeesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 20)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.deptId) query.set('deptId', params.deptId)
  if (params.status) query.set('status', params.status)
  return request(`/api/employees?${query.toString()}`)
}

export function getEmployeeDetailApi(id) {
  return request(`/api/employees/${id}`)
}

export function createEmployeeApi(payload) {
  return request('/api/employees', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function updateEmployeeApi(id, payload) {
  return request(`/api/employees/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function resignEmployeeApi(id, payload) {
  return request(`/api/employees/${id}/resign`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function importEmployeesApi(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request('/api/employees/import', {
    method: 'POST',
    body: formData
  })
}

export async function exportEmployeesApi(params = {}) {
  const query = new URLSearchParams()
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.deptId) query.set('deptId', params.deptId)
  if (params.status) query.set('status', params.status)

  const response = await fetch(`/api/employees/export?${query.toString()}`, {
    headers: {
      Authorization: `Bearer ${getToken()}`
    }
  })
  if (!response.ok) {
    throw new Error('导出失败')
  }
  return response.blob()
}
