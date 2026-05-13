import { request } from './http'

export function getDashboardOverviewApi() {
  return request('/api/dashboard/overview')
}

export function getTodosApi(params) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 10)
  if (params.status) {
    query.set('status', params.status)
  }
  return request(`/api/todos?${query.toString()}`)
}

export function doneTodoApi(id) {
  return request(`/api/todos/${id}/done`, {
    method: 'PUT'
  })
}
