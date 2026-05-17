// 公告前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getNoticesApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.status) query.set('status', params.status)
  if (params.noticeType) query.set('noticeType', params.noticeType)
  return request(`/api/notices?${query.toString()}`)
}

export function getNoticeDetailApi(id) {
  return request(`/api/notices/${id}`)
}

export function createNoticeApi(payload) {
  return request('/api/notices', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function updateNoticeApi(id, payload) {
  return request(`/api/notices/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}

export function deleteNoticeApi(id) {
  return request(`/api/notices/${id}`, {
    method: 'DELETE'
  })
}

export function readNoticeApi(id) {
  return request(`/api/notices/${id}/read`, {
    method: 'POST'
  })
}
