// 报表前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getEmployeeStatsApi(params = {}) {
  const query = new URLSearchParams()
  if (params.deptId) query.set('deptId', params.deptId)
  return request(`/api/reports/employees?${query.toString()}`)
}

export function getAttendanceStatsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('month', params.month)
  if (params.deptId) query.set('deptId', params.deptId)
  return request(`/api/reports/attendance?${query.toString()}`)
}

export function getApprovalStatsApi(params = {}) {
  const query = new URLSearchParams()
  if (params.startDate) query.set('startDate', params.startDate)
  if (params.endDate) query.set('endDate', params.endDate)
  if (params.typeId) query.set('typeId', params.typeId)
  return request(`/api/reports/approvals?${query.toString()}`)
}

export function getAssetStatsApi(params = {}) {
  const query = new URLSearchParams()
  if (params.deptId) query.set('deptId', params.deptId)
  if (params.assetType) query.set('assetType', params.assetType)
  return request(`/api/reports/assets?${query.toString()}`)
}
