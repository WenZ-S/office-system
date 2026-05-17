// 考勤前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getAttendanceRulesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 20)
  if (params.status) query.set('status', params.status)
  return request(`/api/attendance/rules?${query.toString()}`)
}

export function saveAttendanceRuleApi(payload) {
  return request('/api/attendance/rules', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function clockApi(payload) {
  return request('/api/attendance/clock', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function getMyAttendanceApi(params = {}) {
  const query = new URLSearchParams()
  query.set('month', params.month)
  return request(`/api/attendance/my?${query.toString()}`)
}

export function getAttendanceDailyApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.deptId) query.set('deptId', params.deptId)
  if (params.employeeId) query.set('employeeId', params.employeeId)
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  return request(`/api/attendance/daily?${query.toString()}`)
}

export function correctAttendanceDailyApi(id, payload) {
  return request(`/api/attendance/daily/${id}/correct`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}
